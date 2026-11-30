from datetime import date, timedelta
from analyzers.lexer import analizar_lexico
from analyzers.parser import Parser, analizar_lr
from models.inventario import Inventario
from analyzers.semantic import validar_operacion
from analyzers.automata import automatas_por_token


def test_lexer_tokens():
    ts, err = analizar_lexico('REGISTRAR("PARACETAMOL", 500, 100, 0.50, 2027-12-31);')
    assert not err
    assert ts[0]['token'] == 'PALABRA_RESERVADA'
    assert ts[-1]['token'] == 'PUNTO_COMA'


def test_parser_and_lr_accept_one_instruction():
    ts, err = analizar_lexico('CONSULTAR("PARACETAMOL");')
    assert not err
    parsed = Parser(ts).analizar_programa()
    assert parsed[0]['operacion'] == 'CONSULTAR'
    assert analizar_lr(ts)['aceptado']


def test_lr_accepts_multiple_instructions():
    source = 'CONSULTAR("PARACETAMOL");\nSALIDA("PARACETAMOL", 2);\nELIMINAR("PARACETAMOL");'
    ts, err = analizar_lexico(source)
    assert not err
    assert len(Parser(ts).analizar_programa()) == 3
    assert analizar_lr(ts)['aceptado']


def test_inventory_roundtrip(tmp_path):
    db = Inventario(tmp_path / 'test.db')
    data = {'operacion':'REGISTRAR', 'nombre':'PARACETAMOL', 'concentracion':500,
            'cantidad':10, 'precio':0.5,
            'vencimiento':(date.today()+timedelta(days=400)).isoformat()}
    assert validar_operacion(data, db)[0]
    db.ejecutar(data)
    assert db.obtener('PARACETAMOL')['cantidad'] == 10


def test_automata_catalog_has_all_tokens():
    machines = automatas_por_token()
    assert len(machines) == 11
    assert all('afnd' in item and 'afd' in item for item in machines.values())


def test_lexer_reports_unknown_character():
    _, errors = analizar_lexico('CONSULTAR(@);')
    assert errors and errors[0]['caracter'] == '@'
