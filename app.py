import os
from flask import Flask, render_template, request, jsonify
from analyzers.lexer import analizar_lexico, TOKEN_DEFINITIONS
from analyzers.parser import Parser, ErrorSintactico, analizar_lr
from analyzers.semantic import validar_operacion
from analyzers.automata import automatas_por_token
from models.inventario import Inventario

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False
app.config['MAX_CONTENT_LENGTH'] = 1 * 1024 * 1024
store = Inventario(os.environ.get('FARMALEX_DB', os.path.join(BASE_DIR, 'database', 'farmalex.db')))

@app.get('/')
def index():
    return render_template('index.html')

@app.get('/health')
def health():
    return jsonify({'status': 'ok', 'app': 'FarmaLex'})

@app.get('/api/inventario')
def inventario():
    return jsonify(store.listar())

@app.get('/api/catalogo')
def catalogo():
    return jsonify({'tokens': TOKEN_DEFINITIONS, 'automatas': automatas_por_token()})

@app.post('/api/analizar')
def analizar():
    payload = request.get_json(silent=True) or {}
    source = payload.get('texto', '')
    if not isinstance(source, str) or not source.strip():
        return jsonify({'estado':'ERROR', 'mensaje':'Escribe una o más instrucciones antes de analizar.'}), 400
    tokens, errores = analizar_lexico(source)
    base = {'tokens':tokens, 'errores_lexicos':errores, 'catalogo':TOKEN_DEFINITIONS}
    if errores:
        return jsonify({**base, 'estado':'ERROR LÉXICO', 'mensaje':'Hay caracteres o secuencias que no pertenecen al lenguaje FarmaLex.', 'inventario':store.listar()})
    try:
        instrucciones = Parser(tokens).analizar_programa()
    except ErrorSintactico as exc:
        return jsonify({**base, 'estado':'ERROR SINTÁCTICO', 'mensaje':str(exc), 'inventario':store.listar(), 'lr':analizar_lr(tokens)})
    lr = analizar_lr(tokens)
    resultados=[]
    # Validar y ejecutar en orden, conservando la semántica del proceso empresarial.
    for datos in instrucciones:
        valido, mensaje = validar_operacion(datos, store)
        if not valido:
            resultados.append({'operacion':datos['operacion'], 'nombre':datos.get('nombre',''), 'valido':False, 'mensaje':mensaje, 'datos':datos})
            continue
        try:
            valor=store.ejecutar(datos)
            resultados.append({'operacion':datos['operacion'], 'nombre':datos.get('nombre',''), 'valido':True, 'mensaje':valor if isinstance(valor,str) else 'Consulta completada.', 'datos':datos, 'consulta':valor if isinstance(valor,dict) else None})
        except (ValueError, Exception) as exc:
            resultados.append({'operacion':datos['operacion'], 'nombre':datos.get('nombre',''), 'valido':False, 'mensaje':str(exc), 'datos':datos})
    ok=all(x['valido'] for x in resultados)
    return jsonify({'estado':'OPERACIÓN PROCESADA' if ok else 'VALIDACIÓN EMPRESARIAL', 'mensaje':'Análisis léxico, sintáctico y LR completado. Se evaluaron las reglas de negocio.', 'tokens':tokens, 'errores_lexicos':[], 'instrucciones':instrucciones, 'resultados':resultados, 'inventario':store.listar(), 'lr':lr, 'arboles':[x['arbol'] for x in instrucciones], 'catalogo':TOKEN_DEFINITIONS})

@app.errorhandler(413)
def too_large(_):
    return jsonify({'estado':'ERROR','mensaje':'El archivo supera el límite de 1 MB.'}),413

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT',5000)), debug=os.environ.get('FLASK_DEBUG')=='1')
