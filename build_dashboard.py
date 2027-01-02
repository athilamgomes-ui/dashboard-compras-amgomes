#!/usr/bin/env python3
"""
Consolida dados brutos do Microvix (saldos+vendas, notas lançadas, NFes pendentes SEFAZ)
e gera dados.json para o dashboard de compras.

CORREÇÃO BUG 2026-05-21:
- Etapa 3.7 reescrita: zera trânsito para marcas com NF lançada NO ERP nos últimos 30 dias
  (data de lançamento, não emissão), independente do mês de emissão.
- chegadas_mes inclui TODAS as NFs lançadas nos últimos 30 dias (data Lcto recente),
  mesmo se a emissão foi em mês anterior — pois para o gerente, "chegou ontem" significa
  "lançada ontem", não "emitida ontem".
"""
import json, os, sys, re, unicodedata, math
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path('/Users/elkgomes/Desktop/claude/compras')
RAW = ROOT / 'compras_raw.json'

def norm(s):
    if not s: return ''
    s = unicodedata.normalize('NFD', str(s))
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return s.upper().strip()

def load_json(p):
    return json.loads(Path(p).read_text())

raw = load_json(RAW)

# Compat: parser JS antigo gravava 'data_lcto' nas notas; canonizar para 'data_lancamento'.
for n in raw.get('notas', []):
    if 'data_lcto' in n and not n.get('data_lancamento'):
        n['data_lancamento'] = n.pop('data_lcto')
curva = load_json(ROOT / 'curva_marcas.json')
marca_ids = load_json(ROOT / 'marca_ids.json')
forn_marcas = load_json(ROOT / 'fornecedor_marcas.json')

# Fornecedores não-revenda — NF deles deve ser excluída do dashboard inteiramente
IGNORAR_SUBSTRINGS = [s.upper() for s in (forn_marcas.get('_ignorar_no_dashboard') or {}).get('por_nome_substring', [])]
IGNORAR_CNPJS = {re.sub(r'\D','',str(c)) for c in (forn_marcas.get('_ignorar_no_dashboard') or {}).get('por_cnpj', [])}
def fornecedor_ignorado(nome, cnpj=None):
    """Fornecedor não-revenda (serviço, combustível, embalagem...). O CNPJ é a chave
    confiável — o nome varia de grafia entre a API de pendentes e o relatório de notas
    lançadas —, mas o relatório de notas lançadas NÃO traz CNPJ, então o nome continua
    valendo como rede. Passe o CNPJ sempre que a fonte tiver (NFe pendente)."""
    if cnpj:
        if re.sub(r'\D','',str(cnpj)) in IGNORAR_CNPJS: return True
    if not nome: return False
    up = str(nome).upper()
    return any(s in up for s in IGNORAR_SUBSTRINGS)

# Fornecedores de revenda genérica (sem marca rastreada) — só não aparecem no banner
# 'trânsito sem marca', mas seguem contando em chegadas/compras (são compras reais).
SEM_MARCA_OK_SUBSTRINGS = [s.upper() for s in (forn_marcas.get('_transito_sem_marca_ok') or {}).get('por_nome_substring', [])]
def fornecedor_sem_marca_ok(nome):
    if not nome: return False
    up = str(nome).upper()
    return any(s in up for s in SEM_MARCA_OK_SUBSTRINGS)

HOJE = datetime.now()
ANO = HOJE.year
MES = HOJE.month
# Janela MÓVEL de 12 meses (mês corrente + 11 anteriores) — ver coleta_compras.mjs (virada 2027).
INI_JANELA = datetime(ANO - (1 if MES < 12 else 0), MES % 12 + 1, 1)
# ⚠️ 25/12/2026: a lista de lojas e o de-para de empresa saem do `_lojas_meta` do
# curva_marcas.json — NÃO escrever loja fixa aqui. Antes estavam cravados em 5 arquivos e a L6
# (MissBeleza Express, emp 12, inaugurada 16/11) ficou de fora por semanas: as compras dela não
# apareciam em lugar nenhum e o total do grupo mentia em silêncio. Para incluir uma loja nova,
# basta criar o bloco dela em curva_marcas.json + _lojas_meta.
_META = curva.get('_lojas_meta', {})
LOJAS = [l for l in curva if not l.startswith('_')]
EMP_TO_LOJA = {int(v['empresa_id']): l for l, v in _META.items() if l in LOJAS}
assert LOJAS and len(EMP_TO_LOJA) == len(LOJAS), f"curva_marcas.json: loja sem empresa_id em _lojas_meta ({LOJAS} x {EMP_TO_LOJA})"

# ============ ETAPA 3: Mesclar saldos das 4 lojas ============
saldos = raw['saldos']  # {L1:{brandName:{prods:[]}}, ...}

# Aliases para curva → grupos ERP.
# De-para de marcas cadastradas com mais de um grupo no ERP (grafias diferentes do
# mesmo fornecedor). Sem isto o saldo do grupo secundário fica invisível no dashboard.
ALIASES = {
    'CINCO': ['CINCO','5 CINCO'],
    'MIRRA': ['MIRRA','MIRRAS'],
    'YAMA': ['YAMA','YAMÁ'],
    'APICE': ['APICE','APSE'],
    'OTIMO': ['OTIMO','ÓTIMO'],
    # 2026-08-05: grupos duplicados encontrados na auditoria de cobertura.
    'NATHYDRAS': ['NATHYDRAS','NATHY'],   # 819 un de saldo estavam órfãs no grupo 'NATHY'
    'LIZZE': ['LIZZE','LIZZ'],            # grafia truncada, poucas unidades
    # 2026-09-28: o grupo no ERP é 'MADAMELIS' (sem espaço e com um S só); o fornecedor é
    # 'MADAME LIS INDUSTRIA'. Sem o alias a curva 'Madame Liss' não acha o grupo. ⚠️ NÃO usar
    # 'LISS' solto: o ERP tem BABYLISS, FOREVER LISS, LISSE PROFISSIONAL e JONALISSA, que são
    # marcas diferentes.
    'MADAME LISS': ['MADAME LISS','MADAMELIS'],
}

# Produtos a EXCLUIR de uma marca (regex na descrição). Mesmo tratamento do dashboard
# de VENDAS (coleta_top_marcas.mjs, EXCLUIR_PRODUTOS): as lixas Santa Clara são compradas
# em pacote e vendidas/dadas por unidade (troco de loja), então o saldo do ERP carrega
# milhares de unidades que não existem fisicamente e congelam a cobertura da marca nº 1
# do grupo. Sem excluir, Santa Clara aparece com 800+ dias e some do plano de compra.
EXCLUIR_PRODUTOS = {
    'SANTA CLARA': re.compile(r'\bLIXA', re.I),
}

def find_brand_groups(curva_name, all_groups):
    cn = norm(curva_name)
    aliases = ALIASES.get(cn, [cn])
    matches = []
    for g in all_groups:
        gn = norm(g)
        for a in aliases:
            if gn == a or gn.startswith(a+' ') or gn.endswith(' '+a) or a in gn.split(' '):
                matches.append(g)
                break
    return matches

# Coletar TODAS as marcas mencionadas em qualquer loja
all_groups = set()
for loja in LOJAS:
    all_groups.update(saldos[loja].keys())

# Curva geral: união de todas marcas em curva_marcas.json
curva_all = set()
for loja in LOJAS:
    for cv in ('S','A','B'):
        for m in curva.get(loja,{}).get(cv,[]):
            curva_all.add(m)

# Para cada marca da curva, somar produtos das lojas
marcas_out = []
for marca_name in sorted(curva_all):
    groups = set()
    for loja in LOJAS:
        groups.update(find_brand_groups(marca_name, saldos[loja].keys()))
    if not groups:
        # Marca sem grupo (sem match no ERP) → ainda criar para preservar
        marcas_out.append({
            'marca': marca_name,
            'lojas': {l: {'compras_periodo':0,'vendas_60d':0,'saldo_atual':0,'transito':0} for l in LOJAS},
            'compras_mensais_rs': {l:{} for l in LOJAS},
            'produtos': []
        })
        continue
    # Mesclar produtos por codigo
    prod_by_code = {}  # codigo → {codigo, descricao, referencia, L1:{vendas,saldo,transito}, ...}
    lojas_tot = {l: {'compras_periodo':0,'vendas_60d':0,'saldo_atual':0,'transito':0} for l in LOJAS}
    excl_re = EXCLUIR_PRODUTOS.get(norm(marca_name))
    for loja in LOJAS:
        for g in find_brand_groups(marca_name, saldos[loja].keys()):
            for p in saldos[loja][g]['prods']:
                if excl_re and excl_re.search(p.get('d','') or ''):
                    continue  # produto excluído da marca (ex: lixa Santa Clara)
                cod = p['c']
                if cod not in prod_by_code:
                    prod_by_code[cod] = {
                        'codigo': cod, 'descricao': p['d'], 'referencia': p['r'],
                        # por loja, derivado de LOJAS (curva_marcas.json) — não escrever loja fixa
                        **{l: {'vendas':0,'saldo':0,'transito':0} for l in LOJAS},
                    }
                prod_by_code[cod][loja] = {'vendas':p['v'], 'saldo':p['s'], 'transito':p['t']}
                lojas_tot[loja]['vendas_60d'] += p['v']
                lojas_tot[loja]['saldo_atual'] += p['s']
                lojas_tot[loja]['transito'] += p['t']
    marcas_out.append({
        'marca': marca_name,
        'lojas': lojas_tot,
        'compras_mensais_rs': {l:{} for l in LOJAS},
        'produtos': list(prod_by_code.values())
    })

# Map: codigo ERP → marca (para usar em Etapa 3.5 lookup)
codigo_to_marca = {}
for mk in marcas_out:
    for p in mk['produtos']:
        codigo_to_marca[str(p['codigo'])] = mk['marca']

# ============ ETAPA 3.5: Notas lançadas → compras_mensais_rs ============
notas = raw['notas']
# Só a janela móvel de 12 meses
notas = [n for n in notas if (n.get('ano') or 0, n.get('mes') or 0) >= (INI_JANELA.year, INI_JANELA.month)]
print(f"Etapa 3.5: {len(notas)} notas desde {INI_JANELA:%m/%Y}", file=sys.stderr)

# Para cada nota, identificar marca por código de cada item
# e somar valor total da nota (rateado se multi-marca)
def marca_por_fornecedor_nome(forn_str):
    """Lookup substring no fornecedor_marcas.json (por_nome_substring).
    forn_str vem como '410-A M COMERCIO DE COSMETICOS LTDA ME' (com prefixo numérico)."""
    if not forn_str: return None
    up = str(forn_str).upper()
    for substr, marca in forn_marcas.get('por_nome_substring', {}).items():
        if substr.upper() in up:
            return marca
    return None

def attribute_nota(nota):
    """Retorna [(marca, valor_marca)] da nota.
    Estratégia: (1) match por código ERP nos itens; (2) fallback por fornecedor."""
    if not nota['itens']:
        return []
    soma_marca = {}
    soma_total = 0
    for it in nota['itens']:
        m = codigo_to_marca.get(str(it.get('c','')))
        soma_total += it.get('v',0)
        if m:
            soma_marca[m] = soma_marca.get(m, 0) + it.get('v',0)
    valor_nota = nota.get('valor', 0)
    if not soma_marca:
        # Fallback: fornecedor → marca (para NFs cujos produtos não casam por código ERP)
        m_forn = marca_por_fornecedor_nome(nota.get('forn',''))
        if m_forn:
            return [(m_forn, valor_nota)]
        return []
    if len(soma_marca) == 1:
        m = list(soma_marca.keys())[0]
        return [(m, valor_nota)]
    # Multi-marca: rateio proporcional
    if soma_total <= 0:
        return list(soma_marca.items())
    return [(m, valor_nota * v / soma_total) for m,v in soma_marca.items()]

marca_idx = {m['marca']: m for m in marcas_out}
for n in notas:
    if not n.get('loja'): continue
    mes_str = str(n['mes'])
    for marca, valor in attribute_nota(n):
        if marca in marca_idx:
            cm = marca_idx[marca]['compras_mensais_rs'][n['loja']]
            cm[mes_str] = cm.get(mes_str, 0) + valor

# ============ ÚLTIMA ENTRADA POR PRODUTO (qtd + data da última NF lançada) ============
# Para cada (código, loja): a NF lançada mais recente que contém o produto + a qtd entrada.
# Usado para (a) exibir no drilldown e (b) estimar o estoque real quando o saldo do ERP
# está errado: estoque_estimado = última_entrada − vendas_desde_a_entrada.
ult_entrada = {}  # (codigo, loja) -> {'q': qtd, 'data': iso}
# Altamira: a NF de entrada é lançada no ERP em UMA das duas empresas (L1 OU L4),
# mas a mercadoria é fisicamente dividida 50/50 entre as duas lojas na MESMA data.
# Logo a entrada precisa ser registrada nas DUAS lojas (a qtd é dividida por 2 no
# loop de anexação abaixo). Sem isso, a loja irmã fica sem "última entrada"/data.
ALTAMIRA_IRMA = {'L1': 'L4', 'L4': 'L1'}
def _reg_entrada(cod, loja, q, data_ref):
    key = (cod, loja)
    prev = ult_entrada.get(key)
    if prev is None or data_ref > prev['data']:
        ult_entrada[key] = {'q': q, 'data': data_ref}
    elif data_ref == prev['data']:
        prev['q'] += q  # mesma data → soma
for n in notas:
    loja = n.get('loja')
    if not loja: continue
    data_ref = n.get('data_lancamento') or n.get('data')
    if not data_ref: continue
    qpc = {}  # qtd por código dentro desta nota
    for it in n.get('itens', []):
        cod = str(it.get('c',''))
        qpc[cod] = qpc.get(cod, 0) + (it.get('q', 0) or 0)
    # lojas alvo: Altamira (L1/L4) espelha para a loja irmã (mesma entrada, mesma data)
    lojas_alvo = (loja, ALTAMIRA_IRMA[loja]) if loja in ALTAMIRA_IRMA else (loja,)
    for cod, q in qpc.items():
        for lj in lojas_alvo:
            _reg_entrada(cod, lj, q, data_ref)

def _dias_desde(iso):
    try:
        return max(0, (HOJE - datetime.fromisoformat(iso[:10])).days)
    except:
        return 0

# Lojas de Altamira (L1 + L4): a NF de entrada é lançada com a quantidade TOTAL,
# mas o estoque físico é sempre dividido 50/50 entre as duas lojas (ver skill
# dividir-nf). Logo a "última entrada" real de cada loja é metade da qtd da nota.
# O saldo do ERP já reflete a metade — então a qtd de entrada também precisa ser
# dividida, senão a comparação ent>=saldo infla a estimativa de estoque.
LOJAS_DIVIDE_ENTRADA = {'L1', 'L4'}

# Anexar a cada produto: ent (qtd última entrada), ent_data, est (estoque estimado),
# saldo_efetivo = min(saldo ERP, estoque estimado) — conservador contra saldo inflado.
for mk in marcas_out:
    for p in mk['produtos']:
        cod = str(p['codigo'])
        for loja in LOJAS:
            lp = p[loja]
            ent = ult_entrada.get((cod, loja))
            if ent and ent['q'] > 0:
                # Altamira (L1/L4): qtd da nota é total → estoque dividido por 2.
                ent_q = ent['q'] / 2.0 if loja in LOJAS_DIVIDE_ENTRADA else ent['q']
                vd = lp['vendas'] / 60.0
                vendas_desde = min(ent_q, vd * _dias_desde(ent['data']))
                est = max(0, ent_q - vendas_desde)
                lp['ent'] = round(ent_q)
                lp['ent_data'] = ent['data'][:10]
                lp['est'] = round(est)
                # Só usar a estimativa para REDUZIR o estoque quando a última entrada é a
                # fonte dominante (qtd entrada >= saldo ERP). Se o saldo ERP > última entrada,
                # há estoque acumulado de compras anteriores → confiar no ERP (senão a
                # estimativa subestima marcas de alto giro e infla a sugestão).
                if ent_q >= lp['saldo']:
                    lp['saldo_efetivo'] = min(lp['saldo'], est)
                else:
                    lp['saldo_efetivo'] = lp['saldo']
            else:
                lp['saldo_efetivo'] = lp['saldo']

# ============ ETAPA 3.6: NFes pendentes ============
pendentes_by_emp = raw['pendentes']  # {"1":{NFes:[...]}, "3":{...}, ...}

# BRAND_KEYWORDS vem de marca_keywords.json (fonte UNICA, compartilhada com o coletor de
# precificacao coleta_precificacao.mjs). EDITAR SO O JSON. Termos com '\\b' sao regex (word-boundary).
# Nota: Franca Plus multi-marca (Nathydras=Alho Therapy/Acai; Varcare=S.O.S./Moisture/Nutrition);
# Mundial multi-marca (Impala+licenciados infantis); Okajima residuo Tabu/Bozzano.
BRAND_KEYWORDS = {k: v for k, v in load_json(ROOT / 'marca_keywords.json').items() if not k.startswith('_')}

EXCL_CFOP = {
    '5152','6152','5910','6910','5911','6911','5912','6912','5913','6913','5914','6914',
    '5915','6915','5917','6917','5918','6918','1411','2411','3411','5201','6201','5202','6202',
    '5208','6208','5209','6209','5210','6210','5410','6410','5411','6411','5412','6412','5413','6413',
}
EXCL_NAT_RE = re.compile(r'^(REMESSA|AMOSTRA|BONIFIC|DEVOLU|RETORNO|TRANSFER|CONSIGNAC)', re.I)

def detect_marca_nfe(nfe):
    """Detecta marca da NFe pendente. Retorna (marca|None, fonte)"""
    # 1) Descrição: majority rule
    cont = {}
    for p in (nfe.get('Produtos') or []):
        d = norm(p.get('DescricaoProduto',''))
        for marca, kws in BRAND_KEYWORDS.items():
            for kw in kws:
                if kw.startswith('\\b'):
                    if re.search(kw, d):
                        cont[marca] = cont.get(marca,0)+1
                        break
                else:
                    if norm(kw) in d:
                        cont[marca] = cont.get(marca,0)+1
                        break
    # 2) Fornecedor por CNPJ tem precedência
    cnpj = str(nfe.get('DadosEmitente',{}).get('Documento','')).replace('.','').replace('/','').replace('-','')
    if cnpj in forn_marcas.get('por_cnpj', {}):
        return (forn_marcas['por_cnpj'][cnpj], 'cnpj')
    # 3) Substring no nome
    nome = (nfe.get('DadosEmitente',{}).get('Nome') or '').upper()
    for substr, marca in forn_marcas.get('por_nome_substring',{}).items():
        if substr.upper() in nome:
            return (marca, 'nome')
    # 4) Descrição majority
    if cont:
        m = max(cont, key=cont.get)
        return (m, 'descricao')
    return (None, None)

def marca_por_descricao(desc):
    """Detecta marca de UM produto pela descrição (keywords). Retorna marca|None."""
    d = norm(desc)
    for marca, kws in BRAND_KEYWORDS.items():
        for kw in kws:
            if kw.startswith('\\b'):
                if re.search(kw, d): return marca
            else:
                if norm(kw) in d: return marca
    return None

def forn_brand_raw(nfe):
    """String de marca mapeada para o fornecedor (ou None). Ex 'Lizze', 'Vertix+Ricca'."""
    cnpj = str(nfe.get('DadosEmitente',{}).get('Documento','')).replace('.','').replace('/','').replace('-','')
    v = forn_marcas.get('por_cnpj', {}).get(cnpj)
    if v is None:
        nome = (nfe.get('DadosEmitente',{}).get('Nome') or '').upper()
        for substr, marca in forn_marcas.get('por_nome_substring',{}).items():
            if substr.upper() in nome:
                v = marca; break
    return v

def forn_brand_info(nfe):
    """Marca do fornecedor. Retorna (marca_unica|None, is_multi).
    is_multi=True quando o fornecedor é multi-marca (label com '+', ex 'Colorama+Elseve')
    — nesse caso NÃO atribuir todos os produtos a uma marca só; detectar por produto."""
    v = forn_brand_raw(nfe)
    if v is None:
        return (None, False)
    return (None, True) if '+' in v else (v, False)

def detect_marca_produto(prod, forn_single, is_multi):
    """Marca de UM produto: (1) descrição; (2) se não casou e fornecedor é single-brand,
    usa a marca do fornecedor. Multi-marca sem match de descrição → None (órfão)."""
    m = marca_por_descricao(prod.get('DescricaoProduto',''))
    if m: return m
    if not is_multi and forn_single: return forn_single
    return None

def keep_nfe(nfe):
    nat = nfe.get('NaturezaOperacao','') or ''
    if EXCL_NAT_RE.match(nat): return False
    cfops = [str(p.get('CFOP','')) for p in (nfe.get('Produtos') or [])]
    if cfops and all(c in EXCL_CFOP for c in cfops): return False
    return True

# Filtrar pendentes do ano corrente
pendentes_log = {}
all_pendentes = []  # [(loja, nfe)]
for emp_s, data in pendentes_by_emp.items():
    emp = int(emp_s)
    loja = EMP_TO_LOJA.get(emp)
    if not loja: continue
    nfes = (data or {}).get('NFes') or []
    raw_count = len(nfes)
    # Filtrar ano corrente e regras
    kept = []
    for n in nfes:
        de = n.get('DataEmissao')
        if not de: continue
        try:
            dt = datetime.fromisoformat(de.replace('Z','+00:00'))
        except:
            continue
        if (dt.year, dt.month) < (INI_JANELA.year, INI_JANELA.month): continue
        if not keep_nfe(n): continue
        kept.append(n)
        all_pendentes.append((loja, n))
    pendentes_log[loja] = {'raw':raw_count, 'kept':len(kept)}
print(f"Etapa 3.6 pendentes: {pendentes_log}", file=sys.stderr)

# Para cada pendente: detecção PER-PRODUTO (uma NFe pode ter várias marcas — ex.
# distribuidores como Okajima: Colorama+Elseve+Risque). Cada produto é atribuído à
# sua marca; compras_mensais_rs e trânsito somam por marca separadamente. O label
# da chegada combina as marcas curva detectadas (ex "Colorama+Risque").
def add_transito_produto(mk, loja, prod_nfe, qty, pend_floor=False):
    # pend_floor=True: a qtd vem de uma NFe AINDA PENDENTE (não lançada no ERP) →
    # acumula também em 'transito_pend' (piso protegido da Etapa 3.7, que zera só o
    # trânsito de marca que já deu entrada — uma pendente nova segue a caminho).
    def _bump(p):
        p[loja]['transito'] = p[loja].get('transito',0) + qty
        if pend_floor:
            p[loja]['transito_pend'] = p[loja].get('transito_pend',0) + qty
    desc_nfe = norm(prod_nfe.get('DescricaoProduto',''))
    tokens_nfe = set(desc_nfe.split())
    best, best_score = None, 0
    for p in mk['produtos']:
        tokens_erp = set(norm(p.get('descricao','')).split())
        if not tokens_nfe or not tokens_erp: continue
        overlap = len(tokens_nfe & tokens_erp)
        score = overlap / max(len(tokens_nfe), len(tokens_erp))
        if score >= 0.5 and overlap >= 3 and score > best_score:
            best, best_score = p, score
    if best:
        _bump(best)
    else:
        cprod = str(prod_nfe.get('CProd',''))
        novo = next((p for p in mk['produtos'] if p.get('referencia')==cprod and p.get('_origem')=='NFe pendente'), None)
        if not novo:
            novo = {
                'codigo': f'NF-{cprod}', 'descricao': prod_nfe.get('DescricaoProduto',''), 'referencia': cprod,
                **{l: {'vendas':0,'saldo':0,'transito':0} for l in LOJAS},
                '_origem': 'NFe pendente'
            }
            mk['produtos'].append(novo)
        _bump(novo)

# NFs já lançadas no ERP (por número de doc) — uma pendente que JÁ foi lançada
# chegou fisicamente → seu trânsito não deve ser protegido como piso na 3.7.
docs_lancados = {str(n['doc']).lstrip('0') for n in notas if n.get('doc')}

pendentes_processadas = []
# Trânsito em NFe pendente cujos produtos NÃO casaram com nenhuma marca (fornecedor não
# mapeado + descrição sem o nome da marca). Sem isto, essas unidades somem silenciosamente
# das sugestões. Coletamos para EXIBIR no dashboard (banner) — assim nada em trânsito
# desaparece sem aviso. Exclui fornecedores não-revenda (lista _ignorar_no_dashboard).
transito_nao_classificado = []
for loja, nfe in all_pendentes:
    nf_num = str(nfe.get('NumeroNFe') or nfe.get('Numero') or nfe.get('numero') or '').lstrip('0')
    nf_ainda_pendente = nf_num not in docs_lancados  # True = não lançada → segue em trânsito
    forn_single, is_multi = forn_brand_info(nfe)
    valor_total = (nfe.get('ValorAPagar') or nfe.get('Valor') or 0)   # valor LÍQUIDO a pagar da nota (ValorTotalNota NÃO existe nessa API; cai no fallback p/ soma de produtos = menor)
    if not valor_total:
        valor_total = sum(p.get('ValorBruto',0) or 0 for p in (nfe.get('Produtos') or []))
    de = nfe.get('DataEmissao')
    try:
        mes_str = str(datetime.fromisoformat(de.replace('Z','+00:00')).month)
    except:
        mes_str = None
    # Agrupar produtos por marca detectada
    por_marca = {}  # marca -> {valor, prods:[(prod,qty)]}
    for prod_nfe in (nfe.get('Produtos') or []):
        m = detect_marca_produto(prod_nfe, forn_single, is_multi)
        qty = prod_nfe.get('QuantidadeComercial', 0) or 0
        val = prod_nfe.get('ValorBruto', 0) or 0
        g = por_marca.setdefault(m, {'valor':0, 'prods':[]})
        g['valor'] += val
        if qty > 0: g['prods'].append((prod_nfe, qty))
    # Atribuir por marca: compras_mensais_rs + trânsito (só marcas da curva)
    marcas_detectadas = []
    for m, g in por_marca.items():
        if not m: continue
        marcas_detectadas.append(m)
        if m not in marca_idx: continue  # ex Elseve: rótulo só, não está na curva
        if mes_str:
            cm = marca_idx[m]['compras_mensais_rs'][loja]
            cm[mes_str] = cm.get(mes_str, 0) + g['valor']
        mk = marca_idx[m]
        for prod_nfe, qty in g['prods']:
            add_transito_produto(mk, loja, prod_nfe, qty, pend_floor=nf_ainda_pendente)
    # Label da chegada: marcas curva primeiro (ordenadas), depois não-curva; máx 3
    curva_det = [m for m in marcas_detectadas if m in marca_idx]
    fora_det = [m for m in marcas_detectadas if m not in marca_idx]
    ordenadas = sorted(set(curva_det)) + sorted(set(fora_det))
    # Fallback do label: se nenhum produto foi detectado por descrição, usar o label
    # combinado do fornecedor (ex Belliz → 'Vertix+Ricca') só para exibição na chegada.
    label = '+'.join(ordenadas[:3]) if ordenadas else forn_brand_raw(nfe)
    pendentes_processadas.append({'loja':loja, 'nfe':nfe, 'marca':label, 'valor':valor_total})
    # Produtos sem marca detectada nesta NFe pendente (ainda em trânsito) → registrar p/ banner.
    g_none = por_marca.get(None)
    nome_forn = nfe.get('DadosEmitente',{}).get('Nome') or ''
    cnpj_forn = nfe.get('DadosEmitente',{}).get('Documento','')
    if g_none and nf_ainda_pendente and not fornecedor_ignorado(nome_forn, cnpj_forn) and not fornecedor_sem_marca_ok(nome_forn):
        un = round(sum(q for _, q in g_none['prods']))
        if un > 0:
            transito_nao_classificado.append({
                'loja': loja, 'nf': nf_num or '(s/nº)', 'fornecedor': nome_forn[:40],
                'un': un, 'valor': round(g_none['valor'], 2), 'data': (de or '')[:10],
                'amostra': (g_none['prods'][0][0].get('DescricaoProduto','') or '')[:46] if g_none['prods'] else ''
            })

# Recalcular brand-level transito após pendentes
for mk in marcas_out:
    for loja in LOJAS:
        mk['lojas'][loja]['transito'] = sum(p[loja]['transito'] for p in mk['produtos'])

# ============ NOVA ETAPA 3.7: Zerar trânsito baseado em LANÇAMENTO recente ============
# Para cada (marca × loja): se há NF lançada (data_lancamento) nos últimos 30 dias, zerar trânsito
CUTOFF = HOJE - timedelta(days=30)

# Mapa (marca, loja) → True se houve lançamento recente
lanc_recente = {}  # {(marca, loja): [{nota_meta}]}
for n in notas:
    if not n.get('data_lancamento') or not n.get('loja'): continue
    try:
        dt_lcto = datetime.fromisoformat(n['data_lancamento'])
    except:
        continue
    if dt_lcto < CUTOFF: continue
    for marca, valor in attribute_nota(n):
        if marca in marca_idx:
            key = (marca, n['loja'])
            lanc_recente.setdefault(key, []).append({
                'doc': n['doc'], 'data_lancamento': n['data_lancamento'], 'data_emissao': n['data'],
                'valor': valor, 'forn': n['forn']
            })

# Ao zerar, preservar o PISO de trânsito vindo de NFe ainda pendente (transito_pend):
# a marca já deu entrada de UMA nota, mas pode haver OUTRA NFe nova a caminho.
def _zera_transito(mk, loja):
    """Zera o trânsito da marca×loja, mas mantém o piso pendente por produto."""
    for p in mk['produtos']:
        if loja in p:
            p[loja]['transito'] = p[loja].get('transito_pend', 0)
    mk['lojas'][loja]['transito'] = sum(p[loja]['transito'] for p in mk['produtos'] if loja in p)

zerados = []
for (marca, loja), lst in lanc_recente.items():
    mk = marca_idx[marca]
    old = mk['lojas'][loja]['transito']
    if old > 0:
        _zera_transito(mk, loja)
        novo = mk['lojas'][loja]['transito']
        zerados.append({'marca':marca, 'loja':loja, 'transito_zerado':old-novo, 'piso_pendente':novo, 'gatilho':lst[0]['doc']})

# Etapa adicional: zerar tb se há lançamento NO MÊS CORRENTE em compras_mensais_rs (regra original)
mes_str_cur = str(MES)
for mk in marcas_out:
    for loja in LOJAS:
        v = mk['compras_mensais_rs'][loja].get(mes_str_cur, 0)
        if v > 0 and mk['lojas'][loja]['transito'] > 0:
            old = mk['lojas'][loja]['transito']
            _zera_transito(mk, loja)
            novo = mk['lojas'][loja]['transito']
            if old != novo:
                zerados.append({'marca':mk['marca'], 'loja':loja, 'transito_zerado':old-novo, 'piso_pendente':novo, 'gatilho':'compras_mensais_rs'})

print(f"Etapa 3.7: {len(zerados)} (marca×loja) zerados", file=sys.stderr)

# Agregar por marca×loja: saldo_efetivo (Σ produtos), última entrada total, estoque estimado total
for mk in marcas_out:
    for loja in LOJAS:
        mk['lojas'][loja]['saldo_efetivo'] = sum(p[loja].get('saldo_efetivo', p[loja]['saldo']) for p in mk['produtos'])
        mk['lojas'][loja]['ult_entrada'] = sum(p[loja].get('ent', 0) for p in mk['produtos'])
        mk['lojas'][loja]['estoque_estimado'] = sum(p[loja].get('est', p[loja].get('saldo_efetivo', p[loja]['saldo'])) for p in mk['produtos'])

# ============ ETAPA 4: Sugestões ============
# (calculado MAIS ABAIXO, após a integração de lançamentos — assim os produtos
#  sintéticos de lançamento entram na soma por produto da sugestão. Ver bloco
#  "ETAPA 4 (cont.)".)

# ============ CHEGADAS DO MÊS (corrigido) ============
# Inclui:
# A) NFs lançadas nos últimos 30 dias (data_lancamento recente) — independente do mês de emissão.
# B) NFes pendentes com emissão no mês corrente (mantém comportamento).
chegadas = {'mes':MES, 'ano':ANO, **{l: [] for l in LOJAS}}
# A) lançadas nos últimos 45 dias (data de lançamento no ERP), independente do mês de emissão.
CUTOFF_CHEGADAS = HOJE - timedelta(days=45)
nfs_lancadas_keys = set()  # para dedup vs pendentes
for n in notas:
    if not n.get('data_lancamento'): continue
    try:
        dt_lcto = datetime.fromisoformat(n['data_lancamento'])
    except:
        continue
    # Incluir SOMENTE se a NF foi recebida (lançada no ERP) nos últimos 45 dias.
    if dt_lcto < CUTOFF_CHEGADAS:
        continue
    if not n.get('loja'): continue
    # Pular fornecedores não-revenda (postos, embalagens, peças, etc — fornecedor_marcas.json _ignorar_no_dashboard)
    if fornecedor_ignorado(n.get('forn','')):
        continue
    # Marca majoritária
    attrs = attribute_nota(n)
    if attrs:
        marca = max(attrs, key=lambda x: x[1])[0]
    else:
        marca = '(sem marca)'
    chegadas[n['loja']].append({
        'marca': marca, 'valor': n['valor'], 'nf': n['doc'],
        'data': n['data'], 'data_lancamento': n['data_lancamento'],
        'origem': 'lancada', 'fornecedor': n['forn']
    })
    nfs_lancadas_keys.add((n['loja'], n['doc']))

# B) pendentes nos últimos 45 dias (por data de emissão).
# Mesma janela das lançadas — evita o card vir poluído com NFs antigas presas no SEFAZ
# (a API retorna até 90 dias, mas o card só mostra 45d).
for item in pendentes_processadas:
    loja = item['loja']
    nfe = item['nfe']
    de = nfe.get('DataEmissao')
    try:
        dt = datetime.fromisoformat(de.replace('Z','+00:00')).replace(tzinfo=None)
    except:
        continue
    # incluir se emitida nos últimos 45 dias
    if dt < CUTOFF_CHEGADAS:
        continue
    # Pular fornecedores não-revenda (postos, embalagens, peças, etc)
    if fornecedor_ignorado(nfe.get('DadosEmitente',{}).get('Nome',''), nfe.get('DadosEmitente',{}).get('Documento','')):
        continue
    nf_num = str(nfe.get('Numero') or '')
    if (loja, nf_num) in nfs_lancadas_keys:
        continue  # já apareceu como lancada
    chegadas[loja].append({
        'marca': item['marca'] or '(sem marca)',
        'valor': round(item['valor'],2),
        'nf': nf_num,
        'data': de[:10] if de else '',
        'origem': 'pendente',
        'fornecedor': nfe.get('DadosEmitente',{}).get('Nome','')
    })

for loja in LOJAS:
    chegadas[loja].sort(key=lambda x: x.get('data_lancamento') or x.get('data',''), reverse=True)

# ============ HISTÓRICO DE ENTREGAS POR MARCA×LOJA (ano inteiro) ============
# Corrige o bug "todas as curva S dizem 'sem histórico — 1º pedido'": o dashboard lia o
# histórico de `chegadas_mes`, que é uma JANELA DE 45 DIAS. Marca cuja última entrega foi
# há mais de 45 dias parecia nunca ter sido comprada — e a janela de pedido/prazo médio
# caíam no fallback de primeiro pedido. Aqui o histórico é do ANO INTEIRO.
DIAS_RECEM_CHEGOU = 60
CUTOFF_RECEM = HOJE - timedelta(days=DIAS_RECEM_CHEGOU)
historico_entregas = {l: {} for l in LOJAS}   # loja -> marca -> {...}
for n in notas:
    loja = n.get('loja')
    if not loja or not n.get('data_lancamento'): continue
    if fornecedor_ignorado(n.get('forn','')): continue
    try:
        dt_lcto = datetime.fromisoformat(n['data_lancamento'][:10])
    except:
        continue
    attrs = attribute_nota(n)
    if not attrs: continue
    marca_dom = max(attrs, key=lambda x: x[1])[0]
    # unidades por marca dentro da nota (por código; sobra vai p/ a marca dominante)
    un_marca = {}
    for it in n.get('itens', []):
        m = codigo_to_marca.get(str(it.get('c',''))) or marca_dom
        un_marca[m] = un_marca.get(m, 0) + (it.get('q', 0) or 0)
    prazo = None
    if n.get('data'):
        try:
            prazo = max(0, (dt_lcto - datetime.fromisoformat(n['data'][:10])).days)
        except:
            prazo = None
    # Altamira: a NF é lançada em UMA empresa mas a mercadoria é dividida 50/50 → a
    # entrega conta para as DUAS lojas (mesma regra do `ult_entrada`, ver ALTAMIRA_IRMA).
    lojas_alvo = (loja, ALTAMIRA_IRMA[loja]) if loja in ALTAMIRA_IRMA else (loja,)
    divisor = 2 if loja in ALTAMIRA_IRMA else 1
    for lj in lojas_alvo:
        for m, un in un_marca.items():
            h = historico_entregas[lj].setdefault(m, {
                'ultima_lcto': None, 'n_entregas': 0, '_prazos': [], 'un_60d': 0, 'ultima_emissao': None
            })
            h['n_entregas'] += 1
            if h['ultima_lcto'] is None or n['data_lancamento'][:10] > h['ultima_lcto']:
                h['ultima_lcto'] = n['data_lancamento'][:10]
                h['ultima_emissao'] = (n.get('data') or '')[:10]
            if prazo is not None and prazo > 0:
                h['_prazos'].append(prazo)
            if dt_lcto >= CUTOFF_RECEM:
                h['un_60d'] += un / divisor
for lj in LOJAS:
    for m, h in historico_entregas[lj].items():
        pz = h.pop('_prazos')
        h['prazo_medio'] = round(sum(pz)/len(pz)) if pz else None
        h['un_60d'] = round(h['un_60d'])
        h['dias_desde'] = (HOJE - datetime.fromisoformat(h['ultima_lcto'])).days if h['ultima_lcto'] else None
        # "chegou agora": recebeu mercadoria dentro da janela de venda usada no cálculo.
        # A cobertura desses fica INFLADA — o saldo já é o novo, mas a venda de 60 dias é
        # majoritariamente anterior à chegada (saldo novo ÷ venda velha). Não classificar
        # como Excesso/Morto sem antes o giro pós-chegada aparecer.
        h['recem_chegou'] = bool(h['un_60d'] > 0)

# ============ LANÇAMENTOS DE MERCADO (curva S) ============
# Cruza lancamentos.json (lista curada de produtos novos das marcas S) com nossa base de
# produtos. Lançamentos que NÃO temos cadastrados viram entradas com flag '_lancamento'
# nos `produtos[]` da marca — assim aparecem no drilldown do dashboard e nos pedidos.
LANCAMENTOS_PATH = ROOT / 'lancamentos.json'
lancamentos_log = {'total_marcas': 0, 'adicionados': [], 'ja_existentes': []}
if LANCAMENTOS_PATH.exists():
    try:
        lanc_data = load_json(LANCAMENTOS_PATH)
        qtd_loja = int(lanc_data.get('_qtd_sugerida_por_loja', 12) or 12)
        marcas_lanc = lanc_data.get('marcas', {}) or {}
        lancamentos_log['total_marcas'] = sum(1 for v in marcas_lanc.values() if v)
        for marca_nome, lista in marcas_lanc.items():
            if not lista: continue
            mk = marca_idx.get(marca_nome)
            if not mk: continue
            existentes_norm = [norm(p.get('descricao','')) for p in mk['produtos']]
            for item in lista:
                nome_lanc = item.get('nome','').strip()
                if not nome_lanc: continue
                nome_norm = norm(nome_lanc)
                # Match fuzzy ≥40% tokens em algum produto existente
                tokens_lanc = set(t for t in nome_norm.split() if len(t) >= 3)
                ja_tem = False
                for desc_norm in existentes_norm:
                    tokens_ex = set(desc_norm.split())
                    if not tokens_lanc: break
                    overlap = len(tokens_lanc & tokens_ex)
                    if overlap >= 2 and overlap / len(tokens_lanc) >= 0.4:
                        ja_tem = True; break
                if ja_tem:
                    lancamentos_log['ja_existentes'].append(f"{marca_nome}: {nome_lanc}")
                    continue
                # Adiciona como produto sintético (mesma estrutura, com flag)
                novo = {
                    'codigo': f"LANC-{marca_nome[:3].upper()}-{len(mk['produtos'])+1:03d}",
                    'descricao': nome_lanc,
                    'referencia': item.get('categoria',''),
                    **{l: {'vendas': 0, 'saldo': 0, 'transito': 0} for l in LOJAS},
                    '_lancamento': True,
                    '_lancamento_qtd_sugerida': qtd_loja,
                    '_lancamento_fonte': item.get('fonte',''),
                    '_lancamento_url': item.get('url',''),
                    '_lancamento_obs': item.get('obs',''),
                    '_lancamento_categoria': item.get('categoria',''),
                    '_lancamento_descoberto_em': item.get('descoberto_em','')
                }
                mk['produtos'].append(novo)
                lancamentos_log['adicionados'].append(f"{marca_nome}: {nome_lanc}")
        print(f"Lançamentos: {len(lancamentos_log['adicionados'])} novos / {len(lancamentos_log['ja_existentes'])} já cadastrados", file=sys.stderr)
    except Exception as e:
        print(f"warn: falha ao processar lancamentos.json: {e}", file=sys.stderr)

# ============ ETAPA 4 (cont.): Sugestões — APÓS lançamentos integrados ============
# Estoque usado = saldo_efetivo = min(saldo ERP, estoque estimado pela última entrada − vendas).
# A sugestão da marca = SOMA das necessidades POR PRODUTO (alvo de 75 dias), clampada por SKU.
# Não usar o agregado vd*75 da marca: no agregado a sobra de um produto "compensa" a falta de
# outro, subestimando a compra real (estoque não migra entre SKUs). Assim o número da marca =
# soma do detalhamento por produto (reconcilia 1:1 com o drilldown do dashboard). Produtos de
# lançamento (sintéticos) já estão em mk['produtos'] aqui e entram com a qtd fixa sugerida.
curva_order = {'S':0,'A':1,'B':2}

# Faixas de cobertura. Antes só existia falta (Crítico/Atenção/OK) — uma marca com 400
# dias aparecia VERDE como "OK" e o dashboard nunca enxergava SOBRA, que é justamente o
# que o plano de queima de estoque precisa ler.
FAIXAS = [(60,'CRIT'), (90,'WARN'), (180,'OK'), (360,'EXCESSO'), (float('inf'),'MORTO')]
def classifica_cobertura(cob, recem_chegou=False, saldo_loja=None, transito=0, cob_loja=None):
    """Sem venda no período a cobertura vira o sentinela 9999, que caía direto em MORTO.
    Mas "morto" pressupõe mercadoria PARADA — e boa parte desses casos não tem mercadoria
    nenhuma. Separado em três leituras diferentes, porque a ação de cada uma é oposta:
      · sem venda, sem saldo, sem trânsito  -> SEM_ESTOQUE (a loja não trabalha a marca;
        não há o que queimar nem o que comprar — não poluir o plano de queima)
      · sem venda, sem saldo, COM trânsito  -> RECEM (1ª compra a caminho, ainda vai chegar)
      · sem venda, COM saldo parado         -> MORTO de verdade
    """
    if saldo_loja is not None and cob >= 9999:
        if saldo_loja <= 0:
            return 'RECEM' if transito > 0 else 'SEM_ESTOQUE'
    for lim, nome in FAIXAS:
        if cob < lim:
            # Marca que acabou de receber tem cobertura inflada (saldo novo ÷ venda velha):
            # não pode ser rotulada como sobra até o giro pós-chegada aparecer.
            if nome in ('EXCESSO','MORTO') and recem_chegou:
                return 'RECEM'
            # Sobra que vem do TRÂNSITO não é estoque morto: a loja está com pouco e uma
            # remessa grande está a caminho. Se o saldo da LOJA sozinho cobre menos de 180
            # dias, o excesso é do pedido, não da prateleira — a ação é segurar/cancelar
            # com o fornecedor, não queimar. (Ex.: L3 Widi Care com 30 un na loja e 348 un
            # chegando marcava 651 dias / "Morto".)
            if nome in ('EXCESSO','MORTO') and saldo_loja is not None and cob_loja is not None and cob_loja < 180:
                return 'RECEM'
            return nome
    return 'MORTO'

sugestoes = []
for loja in LOJAS:
    for cv in ('S','A','B'):
        for marca in curva.get(loja,{}).get(cv,[]):
            mk = marca_idx.get(marca)
            if not mk: continue
            lj = mk['lojas'][loja]
            vd = lj['vendas_60d'] / 60.0
            saldo_ef = lj.get('saldo_efetivo', lj['saldo_atual'])
            estoque = saldo_ef + lj['transito']
            cob = estoque/vd if vd > 0 else 9999
            sug = 0
            for p in mk['produtos']:
                lp = p.get(loja)
                if not lp: continue
                if p.get('_lancamento'):
                    sug += p.get('_lancamento_qtd_sugerida', 12); continue
                vdp = lp.get('vendas', 0) / 60.0
                ef_p = lp.get('saldo_efetivo', lp.get('saldo', 0))
                sug += max(0, math.ceil(vdp * 75 - ef_p - lp.get('transito', 0)))
            h = historico_entregas.get(loja, {}).get(marca) or {}
            recem = bool(h.get('recem_chegou'))
            sugestoes.append({
                'loja':loja, 'marca':marca, 'curva':cv,
                'venda_60d':lj['vendas_60d'], 'saldo_atual':lj['saldo_atual'],
                'saldo_efetivo':round(saldo_ef), 'ult_entrada':round(lj.get('ult_entrada',0)),
                'transito':lj['transito'],
                'cobertura_dias':round(cob,1), 'sugestao_compra':round(sug),
                'status': classifica_cobertura(cob, recem, saldo_ef, lj['transito'],
                                              (saldo_ef/vd if vd > 0 else 9999)),
                'recem_chegou': recem, 'un_recebidas_60d': h.get('un_60d', 0),
                'ultima_entrega': h.get('ultima_lcto'), 'dias_desde_entrega': h.get('dias_desde'),
                'prazo_medio': h.get('prazo_medio'), 'n_entregas': h.get('n_entregas', 0),
                # Excesso = quanto passa de 180 dias de cobertura. Separado em DUAS ações
                # diferentes: o que já está na loja se queima/transfere; o que ainda está em
                # trânsito se segura/cancela com o fornecedor. Misturar os dois faz o plano de
                # queima prometer liquidação de mercadoria que nem chegou.
                # Venda ZERO com saldo parado = 100% excesso. O `if vd > 0` de antes zerava
                # justamente o pior caso (mercadoria que não gira nada não entrava no plano
                # de queima). Só fica de fora o que não tem saldo nenhum.
                'excesso_un': max(0, round(estoque - vd*180)),
                'excesso_loja_un': max(0, round(saldo_ef - vd*180)),
            })
sugestoes.sort(key=lambda s: (curva_order.get(s['curva'],9), s['cobertura_dias']))

# ============ MONTAR SAÍDA ============
saida = {
    'gerado_em': HOJE.isoformat() + 'Z',
    'periodo': {
        'venda_ini': (HOJE - timedelta(days=60)).strftime('%d/%m/%Y'),
        'venda_fim': HOJE.strftime('%d/%m/%Y'),
        'compra_ini': INI_JANELA.strftime('%d/%m/%Y'),
        'compra_fim': HOJE.strftime('%d/%m/%Y'),
        'ano': ANO
    },
    'marcas': marcas_out,
    'sugestoes': sugestoes,
    'chegadas_mes': chegadas,
    'transito_nao_classificado': sorted(transito_nao_classificado, key=lambda x: -x['un']),
    'historico_entregas': historico_entregas,
    'curva': curva,
    '_meta': {
        'unidade': 'peças',
        'marcas_com_match': sum(1 for m in marcas_out if m['produtos']),
        'sugestoes_total': len(sugestoes),
        'sugestao_total_pecas': sum(s['sugestao_compra'] for s in sugestoes),
        'criticas': sum(1 for s in sugestoes if s['cobertura_dias'] < 60 and s['sugestao_compra']>0),
        'por_status': {st: sum(1 for s in sugestoes if s['status']==st) for st in ('CRIT','WARN','OK','EXCESSO','MORTO','RECEM','SEM_ESTOQUE')},
        'excesso_un_total': sum(s['excesso_un'] for s in sugestoes if s['status'] in ('EXCESSO','MORTO')),
        'excesso_loja_un_total': sum(s['excesso_loja_un'] for s in sugestoes if s['status'] in ('EXCESSO','MORTO')),
        'transito_zerado_count': len(zerados),
        'pendentes_log': pendentes_log,
        'notas_processadas': len(notas),
        'bug_fix_2026_05_21': 'Etapa 3.7 agora zera trânsito baseado em data_lancamento (lançamento ERP) últimos 30 dias, não só mês corrente emissão. Chegadas inclui lançadas recentes independente de mês emissão.'
    }
}

OUT = ROOT / 'dados.json'
OUT.write_text(json.dumps(saida, ensure_ascii=False))
(ROOT / 'dados.js').write_text('window.DADOS = ' + json.dumps(saida, ensure_ascii=False) + ';\n')

print(json.dumps({
    'marcas': len(saida['marcas']),
    'marcas_com_match': saida['_meta']['marcas_com_match'],
    'sugestoes': len(sugestoes),
    'criticas': saida['_meta']['criticas'],
    'transito_zerado': len(zerados),
    'chegadas': {l: len(chegadas[l]) for l in LOJAS},
    'chegadas_lancadas': {l: sum(1 for c in chegadas[l] if c['origem']=='lancada') for l in LOJAS}
}, ensure_ascii=False, indent=2))
