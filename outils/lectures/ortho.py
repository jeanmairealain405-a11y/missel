import subprocess,re
from collections import Counter
OK=set()
def inconnus(txts):
    """mots minuscules absents du dictionnaire français, par texte"""
    mots=[set(re.findall(r"(?<![\w’'-])[a-zà-ÿœæ]{2,}(?![\w-])|(?<=[’'])[a-zà-ÿœæ]{2,}",t)) for t in txts]
    tous=sorted(set().union(*mots)) if mots else []
    r=set(subprocess.run(['hunspell','-i','utf-8','-d','fr','-l'],input='\n'.join(tous),capture_output=True,text=True,env={'LC_ALL':'C.UTF-8','PATH':'/usr/bin:/bin'}).stdout.split())-OK
    return [sorted(m&r) for m in mots]
