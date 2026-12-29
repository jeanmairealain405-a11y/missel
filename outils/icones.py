from playwright.sync_api import sync_playwright
def svg(m): # m = marge de sécurité pour l'icône masquée
    s=112-2*m
    cadre='' if m else '<rect width="112" height="112" fill="#D9A73C"/><rect x="5" y="5" width="102" height="102" fill="#A32A1C"/>'
    fond='<rect width="112" height="112" fill="#1D3C7A"/>' if m else '<rect x="11" y="11" width="90" height="90" fill="#1D3C7A"/>'
    k=.72 if m else 1
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 112 112" width="512" height="512">{cadre}{fond}<g transform="translate(56 56) scale({k}) translate(-56 -56)"><g fill="none" stroke="#8FB0E0" stroke-width="1.6"><path d="M18 94C18 72 26 66 34 72C41 78 34 88 27 84M94 18C94 40 88 47 80 42C72 36 79 26 86 30M94 94C78 94 70 88 76 80C82 73 91 79 87 86M18 18C18 32 23 38 29 34C35 29 29 21 23 25"/></g><path d="M50 24H62V44H82V56H62V88H50V56H30V44H50Z" fill="#F4D27A"/><path d="M56 30V82M36 50H76" stroke="#A32A1C" stroke-width="3" fill="none"/></g></svg>'''
with sync_playwright() as p:
    b=p.chromium.launch()
    for n,m,z in(('icone-512',0,512),('icone-192',0,192),('icone-masque-512',1,512)):
        g=b.new_page(viewport={'width':z,'height':z});g.set_content(f'<body style="margin:0">{svg(m).replace(chr(34)+"512"+chr(34),chr(34)+str(z)+chr(34))}</body>');g.screenshot(path=f'../site/icones/{n}.png')
    b.close()
