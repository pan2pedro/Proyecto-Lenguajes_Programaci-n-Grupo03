from .lexer import TOKEN_DEFINITIONS

def _make(token, edges, start='q0', finals=None):
    finals=finals or ['qf']; states=sorted({start,*finals,*[a for a,_,_ in edges],*[b for _,_,b in edges]},key=lambda x:(x!='q0',x))
    return {'token':token,'estados':states,'inicial':start,'finales':finals,'transiciones':[{'desde':a,'simbolo':s,'hacia':b} for a,s,b in edges]}
def automatas_por_token():
    data={}
    digits=[('q0','0-9','q1'),('q1','0-9','q1')]
    defs={
      'IDENTIFICADOR':([('q0','A-Z','q1'),('q1','A-Z','q1')],['q1']),
      'NUMERO_ENTERO':(digits,['q1']),
      'NUMERO_DECIMAL':([('q0','0-9','q1'),('q1','0-9','q1'),('q1','.','q2'),('q2','0-9','q3'),('q3','0-9','q4')],['q3','q4']),
      'FECHA':([('q0','0-9','q1'),('q1','0-9','q2'),('q2','0-9','q3'),('q3','0-9','q4'),('q4','-','q5'),('q5','0-9','q6'),('q6','0-9','q7'),('q7','-','q8'),('q8','0-9','q9'),('q9','0-9','q10')],['q10']),
      'CADENA':([('q0','"','q1'),('q1','carácter excepto comillas/salto','q1'),('q1','"','qf')],['qf']),
      'PARENTESIS_ABRE':([('q0','(','qf')],['qf']),
      'PARENTESIS_CIERRA':([('q0',')','qf')],['qf']),
      'COMA':([('q0',',','qf')],['qf']),
      'PUNTO_COMA':([('q0',';','qf')],['qf']),
      'ASIGNACION':([('q0','=','qf')],['qf']),
    }
    # Trie exacto para el vocabulario reservado.
    words=['REGISTRAR','ACTUALIZAR','CONSULTAR','SALIDA','ELIMINAR']; trie={}; next_id=1; finals=[]; keyword_edges=[]
    for word in words:
        node=trie
        for ch in word:
            if ch not in node:
                node[ch]={'_id':f'q{next_id}'}; next_id+=1
            node=node[ch]
        finals.append(node['_id'])
    def walk(node, parent='q0'):
        for ch,child in node.items():
            if ch=='_id': continue
            dest=child['_id']; keyword_edges.append((parent,ch,dest)); walk(child,dest)
    walk(trie)
    defs['PALABRA_RESERVADA']=(keyword_edges,finals)
    for token,(edges,finals) in defs.items():
        nfa=_make(token,edges,finals=finals)
        dfa={'token':token,'estados':nfa['estados'],'inicial':'q0','finales':finals,'transiciones':nfa['transiciones']}
        data[token]={'afnd':nfa,'afd':dfa}
    return data
