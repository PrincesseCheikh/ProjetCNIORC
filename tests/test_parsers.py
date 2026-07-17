import sys, json
sys.path.insert(0, '.')
from app.infrastructure.ocr.easyocr.recto_parser  import parse_recto as recto_easy
from app.infrastructure.ocr.easyocr.verso_parser   import parse_verso as verso_easy
from app.infrastructure.ocr.paddleocr.recto_parser import parse_recto as recto_paddle
from app.infrastructure.ocr.paddleocr.verso_parser import parse_verso as verso_paddle

EASY_RECTO = "REPVBLI@UE DU SENEGAL CARTE D IDENTITE CEDEAO N: de la carte didentite 1 05 20020216 00007 6 Prenoms IDY Nom CISSOKHO Dale do noissonco Soro Tallle 16/02/2002 M 175 cm Jou do naissonco SINTHIOU FISSA Dole d0 dolmance DataFoxpkration 13/08/2021 12/08/2031 Cente denregistement REVISION 4 Adresse du domicile PETIT MBAO BRAS DE MER"
EASY_VERSO = 'R E P U B L 1qu E D U s Ç nke g A L Code Pays INFORMATIONS ELEGTORALES SEN Numero d Úlecteur 121397330 RÚgion Departement DAKAR PIKINE Arrondissement THIAROYE Commune MBAO Lieu de vole Bureau 1 ECOLE MOUR SECK 10 NIN 1 352 2011 00623 I<SEn105200202<160000764<<<<<< 0202169M3108125SEn<<<<<<<<<<<0 CISSOKhO<<IDY<<<<<<<<<<<<<<<<'

PADDLE_RECTO = "REPUBLIQUEDU SENEGAL\n1\nCARTEDIDENTITECEDEAO\nNde la carte didentite\n1052002021600007-6\nPrenoms\nIDY\nNom\nCISSOKHO\nDate de naissance\nSexa\nTaille\n16/02/2002\nM\n175.cm\nLieu denaissonc\nSINTHIOUFISSA\nDatededelivianca\nDatadexpiration\n16020\n13/08/20217\n12/08/2031\nCantred'enregistrement\nREVISION4\nAdresse du domicile\nRETITMBAO BRASDEMER"
PADDLE_VERSO = 'CodePays\nINFORMATIONSELECTORALES\n"SEN\n121397330\nNumero delecteur\nRegion.a\nDepartement\nPIKINE\nDAKAR\nArrondissement\nTHIAROYE\nCommane\n4\nMBAO\nLieudevote\nBureau\nECOLEMOURSECK\n10\nNIN1352201100623\nF\nI<SEN105200202<160000764<<<<<<\n0202169M3108125SEN<<<<<<<<<<<0\nCISSOKHO<<IDY<<<<<<<<<<<<<<<<<'

def score(d):
    total = len(d)
    found = sum(1 for v in d.values() if v is not None)
    return f"{found}/{total}"

print("=" * 55)
print("EASYOCR — parser dédié")
r = recto_easy(EASY_RECTO)
v = verso_easy(EASY_VERSO)
print(f"  Recto : {score(r)}  Verso : {score(v)}")
print(json.dumps({**r, **v}, indent=2, ensure_ascii=False))

print("\n" + "=" * 55)
print("PADDLEOCR — parser dédié")
r = recto_paddle(PADDLE_RECTO)
v = verso_paddle(PADDLE_VERSO)
print(f"  Recto : {score(r)}  Verso : {score(v)}")
print(json.dumps({**r, **v}, indent=2, ensure_ascii=False))
