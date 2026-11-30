from datetime import date

class ErrorSintactico(Exception): pass

class Parser:
    def __init__(self,tokens): self.tokens=tokens; self.pos=0
    def actual(self): return self.tokens[self.pos] if self.pos<len(self.tokens) else None
    def consumir(self,tipo):
        t=self.actual()
        if t and t['token']==tipo: self.pos+=1; return t
        linea=t.get('linea', '?') if t else (self.tokens[-1].get('linea','?') if self.tokens else 1)
        esperado=tipo; encontrado=f"{t['token']} ({t['lexema']})" if t else 'fin de entrada'
        raise ErrorSintactico(f'Línea {linea}: se esperaba {esperado}, pero se encontró {encontrado}.')
    def literal(self,tipo): return self.consumir(tipo)['lexema']
    def fin(self): self.consumir('PARENTESIS_CIERRA'); self.consumir('PUNTO_COMA')
    def analizar_programa(self):
        out=[]
        while self.actual(): out.append(self.analizar_instruccion())
        if not out: raise ErrorSintactico('No se encontró ninguna instrucción válida.')
        return out
    def analizar_instruccion(self):
        t=self.actual()
        if not t or t['token']!='PALABRA_RESERVADA': raise ErrorSintactico('Se esperaba una palabra reservada: REGISTRAR, ACTUALIZAR, CONSULTAR, SALIDA o ELIMINAR.')
        op=t['lexema']; self.pos+=1; self.consumir('PARENTESIS_ABRE')
        if op=='REGISTRAR':
            nombre=self.literal('CADENA')[1:-1].strip(); self.consumir('COMA')
            concentracion=int(self.literal('NUMERO_ENTERO')); self.consumir('COMA')
            cantidad=int(self.literal('NUMERO_ENTERO')); self.consumir('COMA')
            n=self.actual()
            if not n or n['token'] != 'NUMERO_DECIMAL': raise ErrorSintactico('Se esperaba NUMERO_DECIMAL para el precio (por ejemplo, 0.50).')
            precio=float(n['lexema']); self.pos+=1; self.consumir('COMA')
            vencimiento=self.literal('FECHA'); self.fin()
            d={'operacion':op,'nombre':nombre,'concentracion':concentracion,'cantidad':cantidad,'precio':precio,'vencimiento':vencimiento}
        elif op in ('ACTUALIZAR','SALIDA'):
            nombre=self.literal('CADENA')[1:-1].strip(); self.consumir('COMA'); cantidad=int(self.literal('NUMERO_ENTERO')); self.fin(); d={'operacion':op,'nombre':nombre,'cantidad':cantidad}
        elif op in ('CONSULTAR','ELIMINAR'):
            nombre=self.literal('CADENA')[1:-1].strip(); self.fin(); d={'operacion':op,'nombre':nombre}
        else: raise ErrorSintactico(f'Operación no implementada: {op}.')
        d['arbol']=construir_arbol(d); return d

def construir_arbol(d):
    op=d['operacion']
    op_node={'REGISTRAR':'REGISTRO','ACTUALIZAR':'ACTUALIZACION','CONSULTAR':'CONSULTA','SALIDA':'SALIDA_OP','ELIMINAR':'ELIMINACION'}[op]
    specs={
      'REGISTRAR':[('PALABRA_RESERVADA',op),('PARENTESIS_ABRE','('),('CADENA',f"\"{d['nombre']}\""),('COMA',','),('NUMERO_ENTERO',str(d.get('concentracion',''))),('COMA',','),('NUMERO_ENTERO',str(d.get('cantidad',''))),('COMA',','),('NUMERO_DECIMAL',f"{d.get('precio',0.0):.2f}"),('COMA',','),('FECHA',d.get('vencimiento','')),('PARENTESIS_CIERRA',')'),('PUNTO_COMA',';')],
      'ACTUALIZAR':[('PALABRA_RESERVADA',op),('PARENTESIS_ABRE','('),('CADENA',f"\"{d['nombre']}\""),('COMA',','),('NUMERO_ENTERO',str(d.get('cantidad',''))),('PARENTESIS_CIERRA',')'),('PUNTO_COMA',';')],
      'SALIDA':[('PALABRA_RESERVADA',op),('PARENTESIS_ABRE','('),('CADENA',f"\"{d['nombre']}\""),('COMA',','),('NUMERO_ENTERO',str(d.get('cantidad',''))),('PARENTESIS_CIERRA',')'),('PUNTO_COMA',';')],
      'CONSULTAR':[('PALABRA_RESERVADA',op),('PARENTESIS_ABRE','('),('CADENA',f"\"{d['nombre']}\""),('PARENTESIS_CIERRA',')'),('PUNTO_COMA',';')],
      'ELIMINAR':[('PALABRA_RESERVADA',op),('PARENTESIS_ABRE','('),('CADENA',f"\"{d['nombre']}\""),('PARENTESIS_CIERRA',')'),('PUNTO_COMA',';')]
    }
    leaves=[{'nombre':typ,'valor':value} for typ,value in specs[op]]
    return {'nombre':'INSTRUCCION','hijos':[{'nombre':op_node,'hijos':leaves}]}

# Constructor SLR(1) para la gramática de FarmaLex: tablas ACTION/GOTO y traza LR.
PRODS=[("S'",['S']),('S',['INSTRUCCION','S']),('S',['INSTRUCCION']),('INSTRUCCION',['REGISTRO']),('INSTRUCCION',['ACTUALIZACION']),('INSTRUCCION',['CONSULTA']),('INSTRUCCION',['SALIDA_OP']),('INSTRUCCION',['ELIMINACION']),('REGISTRO',['REGISTRAR','PARENTESIS_ABRE','CADENA','COMA','NUMERO_ENTERO','COMA','NUMERO_ENTERO','COMA','NUMERO_DECIMAL','COMA','FECHA','PARENTESIS_CIERRA','PUNTO_COMA']),('ACTUALIZACION',['ACTUALIZAR','PARENTESIS_ABRE','CADENA','COMA','NUMERO_ENTERO','PARENTESIS_CIERRA','PUNTO_COMA']),('CONSULTA',['CONSULTAR','PARENTESIS_ABRE','CADENA','PARENTESIS_CIERRA','PUNTO_COMA']),('SALIDA_OP',['SALIDA','PARENTESIS_ABRE','CADENA','COMA','NUMERO_ENTERO','PARENTESIS_CIERRA','PUNTO_COMA']),('ELIMINACION',['ELIMINAR','PARENTESIS_ABRE','CADENA','PARENTESIS_CIERRA','PUNTO_COMA'])]
TERMS={'REGISTRAR','ACTUALIZAR','CONSULTAR','SALIDA','ELIMINAR','PARENTESIS_ABRE','PARENTESIS_CIERRA','CADENA','COMA','NUMERO_ENTERO','NUMERO_DECIMAL','FECHA','PUNTO_COMA','$'}

def _slr_tables():
    nts={p[0] for p in PRODS}; by={n:[] for n in nts}
    for i,(a,b) in enumerate(PRODS): by[a].append((i,b))
    def closure(items):
        s=set(items); changed=True
        while changed:
            changed=False
            for i,dot in list(s):
                rhs=PRODS[i][1]
                if dot<len(rhs) and rhs[dot] in nts:
                    for pi,_ in by[rhs[dot]]:
                        if (pi,0) not in s: s.add((pi,0)); changed=True
        return frozenset(s)
    def goto(I,x): return closure((i,d+1) for i,d in I if d<len(PRODS[i][1]) and PRODS[i][1][d]==x)
    states=[closure({(0,0)})]; trans={}; idx={states[0]:0}; q=0
    symbols=sorted((TERMS|nts)-{'$'})
    while q<len(states):
        I=states[q]
        for x in symbols:
            J=goto(I,x)
            if J:
                if J not in idx: idx[J]=len(states); states.append(J)
                trans[(q,x)]=idx[J]
        q+=1
    first={n:set() for n in nts}; follow={n:set() for n in nts}; follow['S'].add('$')
    changed=True
    while changed:
        changed=False
        for a,rhs in PRODS[1:]:
            if rhs:
                x=rhs[0]
                add={x} if x in TERMS else first[x]
                if not add<=first[a]: first[a]|=add; changed=True
            for j,x in enumerate(rhs):
                if x in nts:
                    trailer=set()
                    if j+1<len(rhs):
                        y=rhs[j+1]; trailer={y} if y in TERMS else first[y]
                    else: trailer=follow[a]
                    if not trailer<=follow[x]: follow[x]|=trailer; changed=True
    action={}; gotot={}; conflicts=[]
    for (s,x),t in trans.items():
        if x in TERMS: action[(s,x)]=('s',t)
        else: gotot[(s,x)]=t
    for s,I in enumerate(states):
        for i,d in I:
            a,rhs=PRODS[i]
            if d==len(rhs):
                if i==0: action[(s,'$')]=('acc',)
                else:
                    for x in follow[a]:
                        key=(s,x); val=('r',i)
                        if key in action and action[key]!=val: conflicts.append((key,action[key],val))
                        action[key]=val
    return states,trans,action,gotot,conflicts

SLR=_slr_tables()
def analizar_lr(tokens):
    states,trans,action,goto,conflicts=SLR
    inp=[]
    for t in tokens:
        term=t['lexema'] if t['token']=='PALABRA_RESERVADA' else t['token']
        inp.append(term)
    inp.append('$'); stack=[0]; cursor=0; trace=[]; accepted=False; error=None
    for _ in range(500):
        state=stack[-1]; sym=inp[cursor]; act=action.get((state,sym))
        if not act: error=f'No existe acción ACTION[{state}, {sym}].'; break
        if act[0]=='s':
            trace.append({'pila':' '.join(map(str,stack)), 'entrada':' '.join(inp[cursor:]), 'accion':f'desplazar {act[1]}'})
            stack.extend([sym,act[1]]); cursor+=1
        elif act[0]=='r':
            pi=act[1]; a,rhs=PRODS[pi]; trace.append({'pila':' '.join(map(str,stack)), 'entrada':' '.join(inp[cursor:]), 'accion':f'reducir {a} → {" ".join(rhs)}'})
            if rhs: del stack[-2*len(rhs):]
            dest=goto.get((stack[-1],a))
            if dest is None: error='Transición GOTO no definida.'; break
            stack.extend([a,dest])
        else:
            trace.append({'pila':' '.join(map(str,stack)), 'entrada':' '.join(inp[cursor:]), 'accion':'ACEPTAR'}); accepted=True; break
    return {'tipo':'SLR(1) / análisis LR', 'aceptado':accepted, 'mensaje':'La secuencia fue aceptada por la tabla SLR(1).' if accepted else (error or 'Se alcanzó el límite de pasos.'), 'traza':trace, 'estados':len(states), 'producciones':[{'id':i,'regla':f'{a} → {" ".join(b)}'} for i,(a,b) in enumerate(PRODS[1:],1)], 'conflictos':len(conflicts)}
