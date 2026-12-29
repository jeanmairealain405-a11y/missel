import re,unicodedata
TIT={'S. Antonii de Padua Confessoris et Ecclesiæ Doctoris':'Saint Antoine de Padoue, Confesseur et Docteur de l’Église','Commemoratio Baptismatis Domini Nostri Jesu Christi':'Commémoraison du Baptême de Notre-Seigneur','Sanctæ Mariæ Sabbato':'De la Sainte Vierge au samedi','Beatæ Mariæ Virginis a Rosario':'Notre-Dame du Rosaire','Die Octavæ Nativitatis Domini':'Octave de la Nativité du Seigneur',
'Feria IV Quattuor Temporum Adventus':'Mercredi des Quatre-Temps de l’Avent','Feria VI Quattuor Temporum Adventus':'Vendredi des Quatre-Temps de l’Avent','S. Joseph Sponsi B.M.V. Confessoris':'Saint Joseph, Époux de la Bienheureuse Vierge Marie, Confesseur',
'Dominica post Ascensionem':'Dimanche après l’Ascension','Feria VI infra Hebdomadam post Ascensionem':'Vendredi après l’Ascension','De missa chrismatis':'Jeudi saint','Feria Quinta in Cœna Domini':'Jeudi saint',
'S. Thomæ Cantuariensis Episcopi et Martyris':'Saint Thomas de Cantorbéry, Évêque et Martyr'}
_n=lambda s:re.sub(r'[^a-z ]','',''.join(c for c in unicodedata.normalize('NFD',s.lower().replace('æ','ae').replace('œ','oe').replace('j','i')) if unicodedata.category(c)!='Mn')).strip()
PAUL=dict(romanos='aux Romains',corinthios='aux Corinthiens',galatas='aux Galates',ephesios='aux Éphésiens',philippenses='aux Philippiens',colossenses='aux Colossiens',thessalonicenses='aux Thessaloniciens',timotheum='à Timothée',titum='à Tite',hebraeos='aux Hébreux',philemonem='à Philémon')
APO=dict(petri='Pierre',iacobi='Jacques',ioannis='Jean',iudae='Jude')
PRO=dict(isaiae='Isaïe',ieremiae='Jérémie',ezechielis='Ézéchiel',danielis='Daniel',ioelis='Joël',osee='Osée',amos='Amos',malachiae='Malachie',zachariae='Zacharie',ionae='Jonas',michaeae='Michée',sophoniae='Sophonie',habacuc='Habacuc',baruch='Baruch')
LIV=dict(sapientiae='de la Sagesse',regum='des Rois',numeri='des Nombres',exodi='de l’Exode',levitici='du Lévitique',genesis='de la Genèse',deuteronomii='du Deutéronome',proverbiorum='des Proverbes',ecclesiastici='de l’Ecclésiastique',esther='d’Esther',iudith='de Judith',tobiae='de Tobie',machabaeorum='des Machabées',esdrae='d’Esdras',nehemiae='de Néhémie',canticorum='du Cantique des cantiques',apocalypsis='de l’Apocalypse',iob='de Job')
SIM={'tractus':'Trait','oratio super populum':'Prière sur le peuple','commemoratio pro vivis':'Mémoire des vivants','pro s petro':'Pour saint Pierre','pro s paulo':'Pour saint Paul','commemoratio s pauli':'Mémoire de saint Paul','pro octava nativitatis':'Pour l’octave de la Nativité','de spiritu sancto':'du Saint-Esprit','omnes':'Tous :','chorus':'Chœur :','responsorium':'Répons','antiphona':'Antienne','alia antiph':'Autre antienne','canticum':'Cantique','omnes respondent':'Tous répondent :','respondent omnes':'Tous répondent :','et ab omnibus respondetur':'Tous répondent :','sacerdos respondet':'Le prêtre répond :','celebrans prosequitur':'Le célébrant poursuit :','et diaconus respondet':'Le diacre répond :','lectio prima':'Première leçon','lectio secunda':'Deuxième leçon','lectio tertia':'Troisième leçon','lectio quarta':'Quatrième leçon','lectio':'Leçon','oratio':'Oraison','hymnus':'Hymne','pro fidei propagatione':'Pour la propagation de la foi','hic genuflectitur et pausatur aliquantulum':'Ici on fléchit le genou et l’on s’arrête un instant.','dicto evangelio exstinguitur cereus paschalis':'Après l’Évangile, on éteint le cierge pascal.','sequentia dicitur usque ad sabbatum in albis inclusive':'La séquence se dit jusqu’au samedi in Albis inclus.','de missa chrismatis':'de la messe chrismale','celebrans benedicit dicens':'Le célébrant bénit en disant :','mox subdit':'Il ajoute aussitôt :','deinde dicitur':'On dit ensuite :'}
def etiq(l):
    m=re.fullmatch(r'<i>\s*(.*?)\s*</i>',l);x=m[1] if m else l
    if '<' in x:
        if _n(re.sub('<[^>]+>','',l))=='humiliate capita vestra deo': return '<b>I</b>nclinez vos têtes devant Dieu.'
        if _n(re.sub('<[^>]+>','',l))=='v oremus' or _n(re.sub('<[^>]+>','',l))=='oremus': return '<i>℣.</i> Prions.'
        return l
    k=_n(x);k=re.sub(r' +',' ',k)
    if k in SIM: return f'<i>{SIM[k]}</i>' if m else SIM[k]
    m2=re.fullmatch(r'psalmus ?',k)
    if m2 and re.search(r'\d+',x): return f"<i>Psaume {re.search(r'[0-9]+',x)[0]}</i>"
    if k.startswith('lectio') and len(k)<90:
        w=k.split()
        if 'pauli' in w and w[-1] in PAUL: return f'Lecture de l’Épître de saint Paul Apôtre {PAUL[w[-1]]}.'
        for a in APO:
            if a in w and 'epistolae' in w: return f'Lecture de l’Épître de saint {APO[a]} Apôtre.'
        if 'actuum' in w: return 'Lecture des Actes des Apôtres.'
        for a in LIV:
            if a in w and 'epistolae' not in w: return f'Lecture du livre {LIV[a]}.'
        for a in PRO:
            if a in w: return f'Lecture du prophète {PRO[a]}.'
    return l
LAB=[]
def beau(t):
    t=re.sub(r'\bBse\b','Bienheureuse',t).replace('T.S. ','Très Sainte ')
    t=re.sub(r'^(Les )?(SS|Ss)\. ','Saints ',t);t=re.sub(r'\bles (SS|Ss)\. ','les saints ',t);t=re.sub(r'\b(SS|Ss)\. ','saints ',t)
    t=re.sub(r'(?<=.)\bS\. ','saint ',t).replace('Margarite','Marguerite')
    t=re.sub(r'\b1e semaine','1re semaine',t);t=re.sub(r'^Ier Dim','1er dim',t).replace('3e dimanche Carême','3e dimanche de Carême')
    t=re.sub(r', dans l’octave de la Fête du Corps du Christ','',t);t=re.sub(r'l’octave de la Fête du Corps du Christ','la 1re semaine après la Pentecôte',t) if False else t
    t=re.sub(r', à la première messe','',t).replace('Nativité du Seigneur, pendant la nuit','Nativité du Seigneur').replace('Jour de la Nativité','Nativité')
    return t
