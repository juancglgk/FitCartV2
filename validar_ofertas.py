"""Auditoría local de ofertas.json. No modifica datos ni llama a ninguna IA."""
import json, re, sys
from pathlib import Path

FILE = Path(sys.argv[1] if len(sys.argv) > 1 else "ofertas.json")

def grams(name):
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(kg|g|gr|ml|cl|l|litros?)\b", str(name).lower())
    if not m: return None
    n = float(m.group(1).replace(',', '.')); u = m.group(2)
    return n * (1000 if u in ('kg','l','litro','litros') else 10 if u == 'cl' else 1)

def main():
    data = json.loads(FILE.read_text(encoding='utf-8'))
    errors, warnings = [], []
    ids = [x.get('id') for x in data]
    if len(ids) != len(set(ids)): errors.append('Hay IDs duplicados.')
    for i, o in enumerate(data, 1):
        name = o.get('producto', f'fila {i}')
        p = o.get('precio'); ps = o.get('precioSocio'); ppk = o.get('precioPorKg'); dto = o.get('descuentoPct')
        if not isinstance(ps, (int,float)) or ps <= 0: errors.append(f'{name}: precioSocio ausente/no positivo.')
        if isinstance(p,(int,float)) and isinstance(ps,(int,float)) and ps > p + 0.02:
            warnings.append(f'{name}: precioSocio ({ps}) superior al precio ({p}).')
        if isinstance(dto,(int,float)) and not 0 <= dto <= 90: warnings.append(f'{name}: descuentoPct sospechoso ({dto}).')
        g = grams(name)
        if g and g > 0 and isinstance(ps,(int,float)) and isinstance(ppk,(int,float)) and ppk > 0:
            esperado = ps * 1000 / g
            rel = abs(esperado - ppk) / max(esperado, 0.01)
            if rel > 0.25: warnings.append(f'{name}: €/kg indicado {ppk:.2f}, calculado {esperado:.2f} (diferencia {rel:.0%}).')
        if not o.get('fechaFin'):
            warnings.append(f'{name}: fechaFin no estructurada; revisar validez: {o.get("validez")}')
        if o.get('origenDato') == 'historico_reutilizado':
            warnings.append(f'{name}: oferta recuperada del histórico, no verificada en esta ejecución.')
    print(f'Ofertas analizadas: {len(data)}\nErrores: {len(errors)}\nAvisos: {len(warnings)}')
    for x in errors: print('ERROR:', x)
    for x in warnings: print('AVISO:', x)
    return 1 if errors else 0
if __name__ == '__main__': raise SystemExit(main())
