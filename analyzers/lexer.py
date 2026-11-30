import re

TOKEN_DEFINITIONS = [
 {'token':'PALABRA_RESERVADA','lexemas':'REGISTRAR, ACTUALIZAR, CONSULTAR, SALIDA, ELIMINAR','regex':r'REGISTRAR|ACTUALIZAR|CONSULTAR|SALIDA|ELIMINAR','lenguaje':'L = {REGISTRAR, ACTUALIZAR, CONSULTAR, SALIDA, ELIMINAR}','conjuntos':'Palabras completas del vocabulario reservado.'},
 {'token':'IDENTIFICADOR','lexemas':'Secuencia de letras mayúsculas','regex':r'[A-Z]+','lenguaje':'L = A⁺','conjuntos':'A = {A, B, …, Z}'},
 {'token':'CADENA','lexemas':'Texto entre comillas dobles','regex':r'"[^"\n]+"','lenguaje':'L = {"w" | w ∈ (Σ − {", LF})⁺}','conjuntos':'Σ: caracteres Unicode imprimibles; se excluyen comillas dobles y salto de línea.'},
 {'token':'NUMERO_ENTERO','lexemas':'Dígitos enteros','regex':r'[0-9]+','lenguaje':'L = N⁺','conjuntos':'N = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9}'},
 {'token':'NUMERO_DECIMAL','lexemas':'Número con 1 o 2 decimales','regex':r'[0-9]+\.[0-9]{1,2}','lenguaje':'L = N⁺ · "." · N¹⁻²','conjuntos':'N = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9}'},
 {'token':'FECHA','lexemas':'Fecha AAAA-MM-DD','regex':r'[0-9]{4}-[0-9]{2}-[0-9]{2}','lenguaje':'L = N⁴ · "-" · N² · "-" · N²','conjuntos':'N = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9}; el calendario se valida semánticamente.'},
 {'token':'PARENTESIS_ABRE','lexemas':'(','regex':r'\(','lenguaje':'L = {"("}','conjuntos':'Σ = {"("}'},
 {'token':'PARENTESIS_CIERRA','lexemas':')','regex':r'\)','lenguaje':'L = {")"}','conjuntos':'Σ = {")"}'},
 {'token':'COMA','lexemas':',','regex':r',','lenguaje':'L = {","}','conjuntos':'Σ = {","}'},
 {'token':'PUNTO_COMA','lexemas':';','regex':r';','lenguaje':'L = {";"}','conjuntos':'Σ = {";"}'},
 {'token':'ASIGNACION','lexemas':'=','regex':r'=','lenguaje':'L = {"="}','conjuntos':'Σ = {"="}'},
]
KEYWORDS={'REGISTRAR','ACTUALIZAR','CONSULTAR','SALIDA','ELIMINAR'}
PATTERN=re.compile(r'(?P<CADENA>"[^"\n]+")|(?P<FECHA>\d{4}-\d{2}-\d{2})|(?P<NUMERO_DECIMAL>\d+\.\d{1,2})|(?P<NUMERO_ENTERO>\d+)|(?P<PARENTESIS_ABRE>\()|(?P<PARENTESIS_CIERRA>\))|(?P<COMA>,)|(?P<PUNTO_COMA>;)|(?P<ASIGNACION>=)|(?P<IDENTIFICADOR>[A-Z]+)')

def analizar_lexico(texto):
    tokens=[]; errores=[]; pos=0; linea=1; columna=1
    while pos < len(texto):
        ch=texto[pos]
        if ch.isspace():
            if ch=='\n': linea+=1; columna=1
            else: columna+=1
            pos+=1; continue
        m=PATTERN.match(texto,pos)
        if not m:
            errores.append({'caracter':ch,'linea':linea,'columna':columna,'posicion':pos,'mensaje':f'Carácter no reconocido: {ch!r}'})
            pos+=1; columna+=1; continue
        tipo=m.lastgroup; lexema=m.group(); real='PALABRA_RESERVADA' if tipo=='IDENTIFICADOR' and lexema in KEYWORDS else tipo
        tokens.append({'token':real,'lexema':lexema,'linea':linea,'columna':columna,'posicion':pos})
        pos=m.end(); columna+=len(lexema)
    return tokens,errores
