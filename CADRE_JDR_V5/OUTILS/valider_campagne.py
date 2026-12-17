#!/usr/bin/env python3
"""Contrôle de continuité MJ, cadre V5 (Python 3, bibliothèque standard).

Reprend le validateur V4.5 et ajoute : citation exacte obligatoire dans la bible
pour chaque renvoi à un passage RP, et empreinte de la sauvegarde."""
import argparse
import copy
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

FIELDS = {
    "pj": "nom histoire fiche statut",
    "pnj": "nom role histoire motivation connaissances statut",
    "factions": "nom motivation moyens statut",
    "lieux": "nom description statut",
    "connexions": "origine_id destination_id conditions distance statut",
    "objets": "nom description quantite unite provenance proprietaire statut lieu_id porteur_id valeur",
    "lots": "nom provenance acces proprietaire objet_ids statut",
    "comptes": "nom solde_pc statut",
    "canon": "nom type description statut visibilite rp_id",
    "quetes": "titre objectif statut prochaine_etape canon_ids dependance_ids",
    "dependances": "nom condition cible mode requis_objets objet_ids quete_ids canon_ids statut prochaine_etape",
    "relations": "acteur_a acteur_b etat raison preuves conditions statut",
    "echeances": "titre responsable date_prevue statut",
    "profils": "acteur_id source_bloc fiche statut",
    "rencontres": "objectif terrain participant_ids profil_ids lot_ids statut",
    "chapitres": "numero nom statut canon_reutilise audit_canon",
}
PROFILE_FIELDS = "ca pv_max pv_actuels caracteristiques js attaques actions reactions capacites ressources vitesse sens xp"
ACTEURS = ("pj", "pnj", "factions")
ALL = tuple(FIELDS)

def validate(folder, ready=False):
    folder = Path(folder)
    errors = []
    def err(msg):
        errors.append(msg)
    def fields(record, names, context):
        if not isinstance(record, dict):
            err(f"{context}: objet JSON attendu")
            return False
        for key in names.split():
            if key not in record:
                err(f"{context}: champ manquant {key}")
        return True
    def nonempty(v):
        return isinstance(v, str) and bool(v.strip())
    def array(v, context):
        if not isinstance(v, list):
            err(f"{context}: liste attendue")
            return []
        return v
    def unique_ids(v, context):
        values = array(v, context)
        if any(not nonempty(x) for x in values):
            err(f"{context}: ID non textuel ou vide")
        ok = [x for x in values if nonempty(x)]
        if len(set(ok)) != len(ok):
            err(f"{context}: ID répété")
        return ok
    try:
        data = json.loads((folder / "campagne.json").read_text(encoding="utf-8"))
        raw = (folder / "journal.jsonl").read_text(encoding="utf-8")
    except (OSError, ValueError) as e:
        return [f"Lecture impossible: {e}"]
    for filename in ["BIBLE_CANONIQUE.md", "DOSSIER_SCENARIO_MJ.md"]:
        if not (folder / filename).is_file():
            err(f"Fichier absent: {filename}")
    if not fields(data, "schema_version meta etat " + " ".join(ALL), "campagne"):
        return errors
    if data.get("schema_version") != 1:
        err("schema_version non supportée")
    meta = data.get("meta")
    state = data.get("etat")
    if not fields(meta, "id nom statut systeme regles_maison version_mj", "meta"):
        return errors
    if not fields(state, "date heure lieu_id chapitre_id combat_id dernier_evenement dernier_rp action_en_attente", "etat"):
        return errors
    records = {}
    groups = {name: {} for name in ALL}
    for group, required in FIELDS.items():
        for i, record in enumerate(array(data.get(group), group)):
            context = f"{group}[{i}]"
            if not fields(record, "id " + required, context):
                continue
            id_ = record.get("id")
            if not nonempty(id_):
                err(f"{context}: ID absent/vide")
                continue
            if id_ in records:
                err(f"{context}: ID dupliqué {id_}")
                continue
            records[id_] = (group, record)
            groups[group][id_] = record
            for key in ("nom", "titre", "objectif", "description", "histoire", "statut", "motivation", "condition", "cible", "prochaine_etape", "raison"):
                if key in required.split() and not nonempty(record.get(key)):
                    err(f"{id_}: {key} vide ou non textuel")
    def ref(val, allowed, context, optional=False):
        if optional and val is None:
            return False
        if not nonempty(val) or val not in records:
            err(f"{context}: référence inconnue {val!r}")
            return False
        if records[val][0] not in allowed:
            err(f"{context}: type de référence incorrect {val}")
            return False
        return True
    def refs(val, allowed, context):
        ids = unique_ids(val, context)
        for id_ in ids:
            ref(id_, allowed, context)
        return ids

    archive = {}
    archive_files = sorted(folder.glob("ARCHIVE_RP*.md"))
    if not archive_files:
        err("Archive RP absente")
    for path in archive_files:
        try:
            txt = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as e:
            err(f"{path.name}: {e}")
            continue
        headings = list(re.finditer(r"^## (RP-\d{6})(?:\s*[-—:].*)?\s*$", txt, re.M))
        for i, m in enumerate(headings):
            rp_id = m.group(1)
            if rp_id in archive:
                err(f"RP dupliqué: {rp_id}")
            passage = txt[m.end():headings[i+1].start() if i+1 < len(headings) else len(txt)].strip()
            if not passage:
                err(f"Passage RP vide: {rp_id}")
            archive[rp_id] = passage
    # V5 : chaque renvoi RP-xxxxxx de la bible doit être suivi d'une citation exacte du passage.
    def norm(t):
        t = t.replace("\u2019", "'").replace("\u00a0", " ").replace("\u202f", " ")
        t = re.sub(r"[«»“”\"‹›]", " ", t)
        return re.sub(r"\s+", " ", t).strip().lower()
    bible_path = folder / "BIBLE_CANONIQUE.md"
    bible = ""
    if bible_path.is_file():
        try:
            bible = bible_path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as e:
            err(f"BIBLE_CANONIQUE.md: {e}")
    marks = list(re.finditer(r"RP-\d{6}", bible))
    groups_rp, current = [], []
    for i, m in enumerate(marks):
        current.append(m)
        nxt = marks[i+1].start() if i+1 < len(marks) else len(bible)
        between = bible[m.end():nxt]
        if i+1 < len(marks) and re.fullmatch(r"(?:[\s,;:·•/&+\-–—]|et)*", between):
            continue
        groups_rp.append((current, between))
        current = []
    for group, segment in groups_rp:
        ids = [m.group(0) for m in group]
        label = "+".join(ids)
        passages = []
        for rid in ids:
            if rid not in archive:
                err(f"Bible: {rid} absent de l'archive RP")
            else:
                passages.append(norm(archive[rid]))
        quotes = [q for q in re.findall(r"«(.+?)»|“(.+?)”|\"(.+?)\"", segment, re.S)]
        quotes = [next(x for x in q if x) for q in quotes if any(q)]
        if not quotes:
            err(f"Bible: {label} sans citation exacte « … » du passage")
            continue
        words = 0
        for q in quotes:
            frags = [norm(f) for f in re.split(r"\[(?:…|\.\.\.)\]", q) if norm(f)]
            words += sum(len(f.split()) for f in frags)
            ok = False
            for text in passages:
                pos, found = 0, True
                for f in frags:
                    j = text.find(f, pos)
                    if j < 0:
                        found = False
                        break
                    pos = j + len(f)
                if found:
                    ok = True
                    break
            if passages and not ok:
                err(f"Bible: citation introuvable dans {label} : « {q.strip()[:50]} »")
        if words < 3:
            err(f"Bible: {label} citation trop courte (3 mots minimum)")
    events, rp_events = {}, {}
    last_num = 0
    last_id = last_rp = None
    for i, line in enumerate(raw.splitlines(), 1):
        if not line.strip():
            continue
        try:
            ev = json.loads(line)
        except ValueError as e:
            err(f"journal ligne {i}: JSON invalide ({e})")
            continue
        if not fields(ev, "id date heure type intention resultat lieu_id rp_id refs", f"journal ligne {i}"):
            continue
        eid = ev.get("id")
        if not isinstance(eid, str) or not re.fullmatch(r"EV-\d{6}", eid):
            err(f"journal ligne {i}: mauvais EV-ID")
            continue
        num = int(eid[3:])
        if num <= last_num:
            err(f"{eid}: ordre non monotone ou doublon")
        if num != last_num + 1:
            err(f"{eid}: rupture dans la numérotation du journal")
        last_num, last_id = num, eid
        events[eid] = ev
        for key in ("date","heure","type","intention","resultat"):
            if not nonempty(ev.get(key)):
                err(f"{eid}: {key} vide")
        ref(ev.get("lieu_id"), ("lieux",), eid, True)
        refs(ev.get("refs"), ALL, eid)
        rid = ev.get("rp_id")
        if rid is not None:
            if not isinstance(rid, str) or rid not in archive:
                err(f"{eid}: passage RP absent {rid!r}")
            elif rid in rp_events:
                err(f"{eid}: RP déjà référencé {rid}")
            else:
                rp_events[rid] = eid
                last_rp = rid
    for rid in archive.keys() - rp_events.keys():
        err(f"{rid}: passage sans événement source")
    if state.get("dernier_evenement") != last_id:
        err("etat.dernier_evenement périmé")
    if state.get("dernier_rp") != last_rp:
        err("etat.dernier_rp périmé")

    for id_, (group, r) in records.items():
        source = r.get("source_event")
        if not (isinstance(source, str) and source in events):
            if not (r.get("statut") == "prepare" and not source and nonempty(r.get("source"))):
                err(f"{id_}: source événementielle absente/inconnue")
        if group == "connexions":
            for key in ("origine_id", "destination_id"):
                ref(r.get(key), ("lieux",), f"{id_}.{key}")
        elif group == "objets":
            ref(r.get("lieu_id"), ("lieux",), id_, True)
            ref(r.get("porteur_id"), ACTEURS, id_, True)
            q = r.get("quantite")
            if q != "inconnue" and (type(q) not in (int,float) or q < 0):
                err(f"{id_}: quantité invalide")
            if r.get("statut") in ("porte", "porté") and not r.get("porteur_id"):
                err(f"{id_}: objet porté sans porteur")
            if r.get("statut") in ("depose", "déposé") and not r.get("lieu_id"):
                err(f"{id_}: objet déposé sans lieu")
            for key in ("provenance","proprietaire","unite"):
                if not nonempty(r.get(key)):
                    err(f"{id_}: {key} vide")
        elif group == "lots":
            refs(r.get("objet_ids"), ("objets",), id_)
        elif group == "comptes":
            q = r.get("solde_pc")
            if q != "non_consolide" and type(q) is not int:
                err(f"{id_}: solde invalide")
        elif group == "canon":
            rid = r.get("rp_id")
            if r.get("visibilite") not in ("public", "prive"):
                err(f"{id_}: visibilité invalide")
            if rid is not None:
                if not isinstance(rid, str) or rp_events.get(rid) != source or rid not in rp_events:
                    err(f"{id_}: RP et événement source incompatibles")
            elif not nonempty(r.get("source")):
                err(f"{id_}: préciser la source du canon sans passage RP")
        elif group == "quetes":
            refs(r.get("canon_ids"), ("canon",), id_)
            for dep in refs(r.get("dependance_ids"), ("dependances",), id_):
                if dep in groups["dependances"] and id_ not in array(groups["dependances"][dep].get("quete_ids"), dep):
                    err(f"{id_}: lien inverse manquant dans {dep}")
        elif group == "dependances":
            obj = refs(r.get("objet_ids"), ("objets",), id_)
            qs = refs(r.get("quete_ids"), ("quetes",), id_)
            cs = refs(r.get("canon_ids"), ("canon",), id_)
            if not qs or not cs:
                err(f"{id_}: dépendance sans quête ou canon lié")
            if r.get("mode") == "objets_exacts":
                n = r.get("requis_objets")
                if type(n) is not int or n < 1 or len(obj) != n:
                    err(f"{id_}: nombre d'objets distincts incohérent (attendu {n!r}, trouvé {len(obj)})")
            elif r.get("mode") != "autre":
                err(f"{id_}: mode inconnu")
            for qid in qs:
                if qid in groups["quetes"] and id_ not in array(groups["quetes"][qid].get("dependance_ids"), qid):
                    err(f"{id_}: lien inverse manquant dans {qid}")
        elif group == "relations":
            for key in ("acteur_a","acteur_b"):
                ref(r.get(key), ACTEURS, id_)
            if not r.get("preuves"):
                err(f"{id_}: relation sans preuve/événement")
        elif group == "profils":
            ref(r.get("acteur_id"), ("pj","pnj"), id_)
            fields(r.get("fiche"), PROFILE_FIELDS, id_ + ".fiche")
        elif group == "rencontres":
            participants = refs(r.get("participant_ids"), ("pj","pnj"), id_)
            profiles = refs(r.get("profil_ids"), ("profils",), id_)
            refs(r.get("lot_ids"), ("lots",), id_)
            if r.get("statut") in ("prepare","prete","active"):
                actors = [groups["profils"][p].get("acteur_id") for p in profiles if p in groups["profils"]]
                if not participants:
                    err(f"{id_}: aucun participant")
                for a in participants:
                    if a not in actors:
                        err(f"{id_}: profil manquant pour {a}")
        elif group == "chapitres":
            refs(r.get("canon_reutilise"), ("canon",), id_)
            number = r.get("numero")
            if type(number) is not int or number < 1:
                err(f"{id_}: numéro de chapitre invalide")
            audit = r.get("audit_canon")
            if fields(audit, "statut justification conflits", id_ + ".audit_canon"):
                if audit.get("statut") not in ("valide","non_applicable","en_cours"):
                    err(f"{id_}: statut d'audit invalide")
                is_current = state.get("chapitre_id") == id_
                strict = is_current or r.get("statut") in ("actif","termine","clos")
                if strict and type(number) is int and number > 1 and (audit.get("statut") != "valide" or not nonempty(audit.get("justification"))):
                    err(f"{id_}: audit interchapitres non validé")
                for conflict in array(audit.get("conflits"), id_):
                    if fields(conflict, "description statut", id_ + ".conflit"):
                        if conflict.get("statut") not in ("resolu","ouvert"):
                            err(f"{id_}: statut de conflit invalide")
                        if strict and conflict.get("statut") != "resolu":
                            err(f"{id_}: conflit canonique non résolu")
    ref(state.get("lieu_id"), ("lieux",), "etat.lieu_id", not ready)
    ref(state.get("chapitre_id"), ("chapitres",), "etat.chapitre_id", not ready)
    ref(state.get("combat_id"), ("rencontres",), "etat.combat_id", True)
    if ready:
        for key in ("id","nom","systeme"):
            if not nonempty(meta.get(key)):
                err(f"meta.{key} non renseigné")
        if meta.get("statut") in ("VIERGE", None, ""):
            err("Modèle vierge, pas une campagne prête")
        if not groups["pj"]:
            err("Aucun PJ renseigné")
        if not events:
            err("Journal vide")
        for key in ("date","heure"):
            if not nonempty(state.get(key)):
                err(f"etat.{key} non renseigné")
    return errors

def selftest():
    template = Path(__file__).resolve().parents[1] / "MODELES_CAMPAGNE"
    base = json.loads((template / "campagne.json").read_text(encoding="utf-8"))
    src = "EV-000001"
    def add(group, id_, **kw):
        base[group].append(dict(id=id_, source_event=src, **kw))
    base["meta"].update(id="TEST", nom="Observatoire fictif", statut="ACTIVE")
    base["etat"].update(date="J1", heure="midi", lieu_id="L-1", chapitre_id="CH-2", dernier_evenement="EV-000002", dernier_rp="RP-000002")
    add("pj","PJ-1",nom="Ari",histoire="Explorateur",fiche={"ca":15},statut="actif")
    add("pnj","NPC-1",nom="Nami",role="Marchande",histoire="Ancienne relieuse",motivation="Vendre ses biens",connaissances=["trois clefs"],statut="actif")
    add("lieux","L-1",nom="Observatoire",description="Porte à six logements de cuivre",statut="connu")
    for i in range(1,7):
        add("objets",f"O-{i}",nom=f"Clef {i}",description="Cuivre",quantite=1,unite="pièce",provenance="Observatoire",proprietaire="Nami" if i<=3 else "inconnu",statut="porte" if i<=3 else "inconnu",lieu_id=None,porteur_id="NPC-1" if i<=3 else None,valeur="inconnue")
    add("canon","C-1",nom="Sceau",type="condition",description="Six clefs de cuivre ouvrent la porte.",statut="revele",visibilite="public",rp_id="RP-000001")
    add("quetes","Q-1",titre="Retrouver les clefs",objectif="Ouvrir l'observatoire",statut="ouverte",prochaine_etape="Interroger Nami",canon_ids=["C-1"],dependance_ids=["D-1"])
    add("dependances","D-1",nom="Sceau",condition="Six clefs",cible="Observatoire",mode="objets_exacts",requis_objets=6,objet_ids=[f"O-{i}" for i in range(1,7)],quete_ids=["Q-1"],canon_ids=["C-1"],statut="bloque",prochaine_etape="Trouver les trois clefs de Nami")
    add("chapitres","CH-1",numero=1,nom="Découverte",statut="clos",canon_reutilise=[],audit_canon={"statut":"non_applicable","justification":"Premier chapitre","conflits":[]})
    add("chapitres","CH-2",numero=2,nom="Recherche",statut="actif",canon_reutilise=["C-1"],audit_canon={"statut":"valide","justification":"Les six clefs et leur rôle demeurent inchangés.","conflits":[]})
    for i, actor in enumerate(("PJ-1","NPC-1"),1):
        add("profils",f"P-{i}",acteur_id=actor,source_bloc="Fiche test",fiche={k:"donnée de test" for k in PROFILE_FIELDS.split()},statut="pret")
    add("rencontres","R-1",objectif="Contestation fictive",terrain="Salle",participant_ids=["PJ-1","NPC-1"],profil_ids=["P-1","P-2"],lot_ids=[],statut="prete")
    events = [
        dict(id=src,date="J1",heure="matin",type="revelation",intention="Lire la porte",resultat="Six clefs exactes",lieu_id="L-1",rp_id="RP-000001",refs=["C-1","D-1","Q-1"]),
        dict(id="EV-000002",date="J1",heure="midi",type="enquete",intention="Trouver des clefs",resultat="Nami en possède trois",lieu_id="L-1",rp_id="RP-000002",refs=["NPC-1","O-1","O-2","O-3","CH-2"])
    ]
    archive = "# Test fictif\n\n## RP-000001\nLa porte réclame six clefs de cuivre.\n\n## RP-000002\nNami possède trois de ces clefs.\n"
    def run_case(label, mutate=None, raw=archive, expect=False, journal=None, bible=None):
        d = copy.deepcopy(base)
        if mutate:
            mutate(d)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p/"campagne.json").write_text(json.dumps(d,ensure_ascii=False),encoding="utf-8")
            (p/"journal.jsonl").write_text("\n".join(json.dumps(e,ensure_ascii=False) for e in (events if journal is None else journal)),encoding="utf-8")
            (p/"ARCHIVE_RP.md").write_text(raw,encoding="utf-8")
            (p/"DOSSIER_SCENARIO_MJ.md").write_text("Support fictif de test",encoding="utf-8")
            (p/"BIBLE_CANONIQUE.md").write_text("Support fictif de test" if bible is None else bible,encoding="utf-8")
            errs = validate(p,True)
            passed = (not errs) == expect
            print(("OK" if passed else "ÉCHEC")+": "+label)
            if not passed:
                print("  "+ "; ".join(errs))
            return passed
    checks = [
        not validate(template), bool(validate(template,True)),
        run_case("État synthétique valide (six clefs, trois détenues, quête, chapitre 2)",expect=True),
        run_case("Objet effacé",lambda d:d["objets"].pop()),
        run_case("Condition numérique modifiée",lambda d:d["dependances"][0].update(requis_objets=3)),
        run_case("Objet dupliqué",lambda d:d["dependances"][0]["objet_ids"].__setitem__(5,"O-1")),
        run_case("Archive RP perdue",raw=archive.split("## RP-000002")[0]),
        run_case("Combat sans profil",lambda d:d["rencontres"][0]["profil_ids"].pop()),
        run_case("Conflit interchapitres non résolu",lambda d:d["chapitres"][1]["audit_canon"]["conflits"].append({"description":"Nombre de clefs contradictoire","statut":"ouvert"})),
        run_case("Point de reprise périmé",lambda d:d["etat"].update(dernier_evenement=src)),
        run_case("Biographie PNJ absente",lambda d:d["pnj"][0].pop("histoire")),
        run_case("Lien causal effacé de la quête",lambda d:d["quetes"][0].update(dependance_ids=[])),
        run_case("Événement source perdu",lambda d:d["canon"][0].update(source_event="EV-999999")),
        run_case("Journal amputé",journal=events[1:]),
        run_case("Bible sans citation exacte (cas TECH-05)",bible="J1 • RP-000001 • La porte veut six clés."),
        run_case("Bible avec citation altérée",bible="## CAN-1 · RP-000001\n« La porte réclame trois clefs de cuivre. »"),
        run_case("Bible avec citations exactes",bible="## CAN-1 · RP-000001\n« La porte réclame six clefs de cuivre. »\n\n## CAN-2 · RP-000002\n« Nami possède trois de ces clefs. »",expect=True),
    ]
    print(f"{sum(checks)}/{len(checks)} tests réussis (dont 2 vérifications du modèle vierge).")
    return 0 if all(checks) else 1

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dossier",nargs="?",type=Path)
    parser.add_argument("--ready",action="store_true",help="exige un état de campagne initialisé")
    parser.add_argument("--selftest",action="store_true",help="exécute les tests synthétiques")
    args = parser.parse_args()
    if args.selftest:
        return selftest()
    if args.dossier is None:
        parser.error("indiquer un dossier actif ou --selftest")
    errors = validate(args.dossier,args.ready)
    if errors:
        print("VALIDATION REFUSÉE :")
        for e in errors:
            print(" - "+e)
        return 1
    print("VALIDATION STRUCTURELLE OK — contrôle narratif et mécanique manuel toujours requis.")
    h = hashlib.sha256()
    for path in [args.dossier/"campagne.json", args.dossier/"journal.jsonl", *sorted(args.dossier.glob("ARCHIVE_RP*.md")), args.dossier/"BIBLE_CANONIQUE.md"]:
        h.update(path.name.encode("utf-8") + b"\0" + path.read_bytes() + b"\0")
    print(f"Empreinte de la sauvegarde : {h.hexdigest()[:12]} (registre, journal, archive, bible)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
