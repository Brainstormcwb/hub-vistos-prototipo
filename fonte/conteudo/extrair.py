import re,html,sys
def txt(h):
    h=re.sub(r'<!--[\s\S]*?-->','',h)
    m=re.search(r'<main[\s\S]*</main>',h) 
    h=m[0] if m else h
    h=re.sub(r'<(script|style|svg|noscript|nav|header|footer|form)\b[\s\S]*?</\1>','',h)
    h=re.sub(r'<h(\d)[^>]*>',lambda m:'\n'+'#'*int(m[1])+' ',h); h=re.sub(r'<li[^>]*>','\n- ',h); h=re.sub(r'</(p|h\d|li|div|summary|details)>','\n',h)
    t=html.unescape(re.sub(r'<[^>]+>','',h))
    return re.sub(r'\n\s*\n+','\n',re.sub(r'[ \t]+',' ',t)).strip()
print(txt(open(sys.argv[1],encoding='utf8').read()))
