import json,glob
def charmap():
    order=json.load(open('work/order.json'))
    s=''.join(open(f,encoding='utf8').read() for f in sorted(glob.glob('work/labels/*.txt')))
    return {order[i]:c for i,c in enumerate(s)}
