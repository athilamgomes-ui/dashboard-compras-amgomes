# CHANGELOG — Mapeamentos de Marca (Dashboard de Compras)

Toda mudança de `curva_marcas.json`, `marca_ids.json`, `fornecedor_marcas.json`, `BRAND_KEYWORDS`
ou `_ignorar_no_dashboard`/`_transito_sem_marca_ok` entra AQUI como entrada datada — nunca mais no
CLAUDE.md global (que estava virando um ledger de 40KB). O histórico até 01/07/2026 está preservado
em RUNBOOK_COMPRAS.md (bullets de `fornecedor_marcas.json` / `marca_ids.json`).

Formato: `## AAAA-MM-DD — <Marca>` + o que mudou em cada arquivo + NF/fornecedor que motivou.

<!-- novas entradas abaixo -->

## 2026-12-25 — Labotrat, Belkit (S) + Magic Color, AMMO Beauty (B)

**Motivo:** o relatório de compras 2026 (pedido do Athila) mostrou R$ 176.799 — 8,2% de tudo que o
grupo comprou no ano — em marcas **fora da curva**, invisíveis no dashboard. Não era erro de
cadastro: 98,8% já tinham grupo de marca correto no ERP, só não estavam na curva S/A/B. As quatro
maiores somavam R$ 126,9 mil (72% do bolo). Athila definiu: **Labotrat e Belkit = S; Magic Color e
AMMO Beauty = B**.

Compras 2026 por marca (notas lançadas): Labotrat R$ 50.339 (forn LABOTRAT DISTRIBUIDORA, 4 NFs,
4 lojas) · Belkit R$ 41.890 (forn BRK LABORATORIOS 10 NFs + Ado Administradora de Marcas) ·
Magic Color R$ 18.982 (forn VLS COMERCIO ATACADISTA, 3 NFs) · AMMO Beauty R$ 15.712 (forn EAP
COMERCIO, multi-marca com Phallebeuty).

| Arquivo | Mudança |
|---|---|
| `curva_marcas.json` | Labotrat+Belkit em **S** nas 5 lojas; Magic Color em **B** nas 5; AMMO Beauty em **B** em L1/L4/L5/L6 (não tem grupo na L3 — incluir criaria marca vazia) |
| `marca_ids.json` | Labotrat=**981** (lido do header do ERP na coleta); chave **`Bellkit` → `Belkit`** (ver armadilha abaixo). Magic Color=861 e AMMO Beauty=855 já existiam e foram confirmados pela coleta |
| `marca_keywords.json` | Labotrat=`['LABOTRAT']` · Belkit=`['BELKIT','NEW HAIR','PERFECT SKIN']` (só 42% das descrições trazem BELKIT; NEW HAIR e PERFECT SKIN são linhas exclusivas dela, conferido) · AMMO Beauty=`['\bAMMO BEAUTY\b']` (`\bAMMO\b` sozinho colide com YAMÁ) · Magic Color=`['MAGIC MATIZADOR']` (só 16% trazem MAGIC; `MATIZADOR` sozinho aparece em 16 marcas) |
| `fornecedor_marcas.json` | `por_nome_substring`: LABOTRAT→Labotrat, BRK LABORATORIOS→Belkit, VLS COMERCIO ATACADISTA→Magic Color. `por_cnpj` 11761463000192 corrigido para `Belkit`. **EAP e Ado NÃO mapeados por fornecedor** — são multi-marca (EAP=AMMO+Phallebeuty; Ado=BTH+Belkit+Ludurana), vão só por descrição |
| `coleta_compras.mjs` (dashboard-equipe) | passou a **guardar o id da marca** que já lia do header `Marca: NOME (id)` e jogava fora (campo `id` no bloco de cada marca, nas 2 passadas e no merge). Evita viagem ao ERP toda vez que uma marca nova precisa de código |

⚠️ **Armadilha `Bellkit` × `BELKIT`:** o grupo no ERP é BELKIT (um L só), mas o `marca_ids.json` e o
`por_cnpj` tinham `Bellkit`. Com a grafia errada o CNPJ da BRK atribuía a uma marca que não existe
em `marca_idx` e **o valor sumia em silêncio** — mesma classe de erro do NATHY/Nathydras.

**Verificação:** reconciliação `🔴 curva NÃO refletida: 0` · `⚠️ fora da curva: 0`. As 4 marcas
aparecem com 19 linhas de sugestão. Achados imediatos: **Belkit L4 em CRÍTICO** (550 un vendidas em
60 dias, 286 em estoque, 30 dias de cobertura, sugestão 761 un) e **Belkit L6 em 82 dias**. Labotrat
tem 3.317 un paradas nas 5 lojas com giro baixo (37–83 un/60d) — comprou-se R$ 50 mil no ano sem
controle de cobertura.

## 2026-09-28c — Lisse, Cless, Dona Pele e Payot (banner zerado)

**Lisse = 307** (grupo `LISSE PROFISSIONAL`), fabricante **MOTIVO INDUSTRIA** (CNPJ
08785274000145). NFs **3463 (R$17.419, 658 un, 47 itens) e 3464 (R$1.254, 120 un)**, ambas L1,
24/09. Keyword `\bLISSE\b` — conferido: só aparece no grupo LISSE PROFISSIONAL (95 produtos).
Não precisou de alias: "Lisse" casa com "LISSE PROFISSIONAL" pelo prefixo, e **só com ele**.
Curva B nas 4 lojas; as 4 já tinham estoque (L1 109, L3 84, L4 24, L5 87) sem estar na curva.

**Cless = 54** (Athila informou, conferido no ERP), **CLESS COMERCIO** (CNPJ 06034119000323),
NF 133962 L3 R$7.596, 648 un. Itens vêm com prefixo `CL `/`LG ` e **não** trazem o nome da
marca → mapeamento por fornecedor. Keyword `\bCLESS\b` (só no grupo CLESS, 57 produtos).

**Dona Pele = 310**, **CHROMA COSMETICOS** (CNPJ 13227874000128), NFs 23576 L4 + 23588 L3.
13 de 13 itens casaram com o grupo DONA PELE. Keyword `DONA PELE` (exclusiva do grupo).

**Payot = 937**, **VILLE COMERCIO DE COSMETICOS** (CNPJ 02167473000294) — **4 NFs, uma por
loja**: 81827 L1, 81829 L3, 81828 L4, 82060 L5, R$4.798 cada (~R$19 mil). Identificado pelos
itens "PRIMER FACIAL BLUR **PAYOT**" e displays "PAYOT 2024/2025", + 10 itens casando com o
grupo PAYOT. ⚠️ **Payot NÃO ganhou keyword**: a palavra "PAYOT" aparece em 10 produtos dos
grupos **BOCA ROSA (8) e BOCA ROSA BEAUTY (2)** — keyword roubaria produtos dessas marcas.
Fica só por fornecedor (CNPJ + nome).

Resultado: **banner de trânsito sem marca ZERADO** (7 → 0 NFes).

⚠️ Leitura de negócio que apareceu junto: **Cless e Payot chegam com o estoque já parado.**
Cless tem 1.079 un nas 4 lojas vendendo 198/60d e recebe mais 648 (L3 fica com 1.880 dias);
Payot vende 2 un/60d no grupo inteiro e recebe 618 un. Registrado para a conversa com os
fornecedores, junto com a análise da Lisse (ver resposta ao Athila em 28/09).

## 2026-09-28 — Madame Liss (907), fornecedor MADAME LIS
Athila informou: **Madame Liss = 907**, mapear em todas as empresas. Motivou a **NF 4064, L1,
R$10.108, 27 itens, 360 un** (fornecedor MADAME LIS INDUSTRIA E COMERCIO DE COSMETICOS LTDA,
CNPJ 10481819000171, emissão 21/09) — **primeira compra** desse fornecedor no ano.

- `marca_ids["Madame Liss"] = [907]` — **código conferido no ERP** por consulta headless:
  `Marca: MADAMELIS (907)`.
- `fornecedor_marcas`: `por_cnpj["10481819000171"]` **e** `por_nome_substring["MADAME LIS"]`.
  ⚠️ O mapeamento por fornecedor aqui é **obrigatório**: nenhum dos 27 itens da NF traz o nome da
  marca na descrição (são "MASK PRO MASCARA…", "SHAMPOO ANTIRRESIDUOS 1L", "MASCARA REPAIR
  SOLUTION 300ML"), então keyword sozinha não resolveria.
- `marca_keywords["Madame Liss"] = ["MADAMELIS","MADAME LISS"]` — vale para os produtos **já
  cadastrados** no ERP, que trazem MADAMELIS na descrição.
- `curva_marcas`: **B nas 4 lojas** (pedido do Athila). B é o default de marca nova — se a margem
  for ≥17% e não puder faltar, é caso de S.
- **`ALIASES` em build_dashboard.py: `'MADAME LISS': ['MADAME LISS','MADAMELIS']`** — o grupo no
  ERP é `MADAMELIS` (sem espaço, um S só) e sem o alias a curva não acharia o grupo.
  ⚠️ NÃO usar `LISS` solto: o ERP tem **BABYLISS (142), FOREVER LISS (355), LISSE PROFISSIONAL
  (307) e JONALISSA BIJOUX (1037)** — marcas diferentes. Alias conferido: casa só MADAMELIS.

Situação hoje: só a **L4** tem produtos taggeados no grupo (14 produtos, 116 un, **zero venda em
60 dias**) e a compra nova entrou pela **L1**. Ou seja, a marca deve aparecer como "chegou agora"
na L1 e como estoque parado na L4 até começar a girar.

## 2026-09-24 — QUMORY → Yama (fornecedor marca-única)

Athila informou: fornecedor **QUMORY DISTRIBUIDORA DE COSMETICOS LTDA** (CNPJ **40286926000100**) é a
marca **Yama**. A marca já estava mapeada (marca_ids Yama=[57]; curva nas 4 lojas; keyword YAMA). Faltava
só o fornecedor — as descrições em maioria NÃO trazem "YAMA" (linha Nano Infusion coloração, tonalizantes,
oxidante, pó descolorante, shampoos profissionais), então a keyword só pegava alguns itens e 3 NFes ficavam
com "⚠️ marca não mapeada" na precificação: **NF 51542 (16 itens) + 50865 (37) L1, NF 50863 (40) L4**.

- **`fornecedor_marcas.json`** `por_cnpj`: `"40286926000100": "Yama"` (precificação casa por CNPJ) +
  `por_nome_substring`: `"QUMORY": "Yama"` (nota LANÇADA de compras não traz CNPJ). Fornecedor marca-única.

Sem mudança em marca_ids/curva/keywords (Yama já completa). Rebuild + recoleta clareiam o pendente.

## 2026-09-24 — IMBECOR → Kiss (New York), código 288

Athila informou: fornecedor **IMBECOR PRODUTOS DE BELEZA LTDA** (CNPJ **11235228000500**) é a marca
**Kiss New York** (código ERP **288**). A marca tinha keyword (KISS) e curva (Kiss, 3 lojas), mas **faltava
o código no marca_ids** — adicionado `"Kiss": [288]`. Fornecedor marca-única: os 36 itens da NF 32380 L1
são todos linha **RK / Ruby Kisses** (a descrição usa "RK ..." em vez de "KISS", então a keyword não pegava
e a NF ficava "⚠️ marca não mapeada").

- **`marca_ids.json`**: `"Kiss": [288]`.
- **`fornecedor_marcas.json`** `por_cnpj`: `"11235228000500": "Kiss"` + `por_nome_substring`: `"IMBECOR": "Kiss"`.

Nome canônico mantido "Kiss" (igual curva/keywords já existentes), não "Kiss New York", pra alinhar o de-para.

## 2026-09-24 — Nat Beauty → Martini (856) + Mundial (multi-marca) → Impala

**NATY BEAUTY LTDA** (CNPJ **13413341000130**) = marca **Martini** (acessórios de salão: bigudim, pincel,
escova, espátula, dosador — marca-única). Athila informou código **856**. Era o fornecedor "sem marca" que
tinha ficado pendente no trânsito (NFs 9951 L4 / 9952 L5 / 9953 L3, ~1.584 un).
- `marca_ids.json`: `"Martini": [856]`.
- `fornecedor_marcas.json` `por_cnpj` `"13413341000130"` + `por_nome_substring` `"NATY BEAUTY"` → Martini.

**MUNDIAL DISTRIBUIDORA** (CNPJ **12744404000500**) = **multi-marca** (Athila confirmou). É ~96% **Impala**
(esmaltes + removedor TiraEsmalt) + linhas infantis licenciadas (Barbie/Hot Wheels/Frozen/Moana/Giz). NÃO
mapear o CNPJ todo pra Impala (rotularia errado os infantis). Usado o mecanismo **multi-marca por-item** da
precificação: `por_cnpj "12744404000500": "Impala+Barbie"` → o coletor resolve cada item pela candidata cujo
relatório de preço o contém; só marcas COM código resolvem (Impala=22), então os itens Impala (toda a NF
771796, e a 771795) viram Impala e os ~15 itens infantis ficam pendentes até terem marca/código próprios.
Só por CNPJ (precificação); no compras o Mundial segue pela keyword IMPALA (nota lançada não traz CNPJ).

## 2026-09-24 — KARINA A. GARCIA PINHEIRO - ME → excluído (prestador de serviço)

Athila confirmou: fornecedor de **serviço**, não revenda. Adicionado a `_ignorar_no_dashboard` por
**CNPJ 18780646000102** + nome **"KARINA A. GARCIA"**. Some do card chegadas_mes e não entra em
compras_mensais_rs; na precificação a NF 2357 L4 (18 itens) sai da tela na próxima coleta.

## 2026-09-16 — BUG: estoque de produto parado não aparecia (72% do saldo fora da tela)

Athila viu a CBB com estoque diferente do ERP "sendo que foi atualizado ontem à noite".
A atualização estava em dia — o erro era de **cobertura do relatório**, não de horário.

**Causa (verificada):** `coleta_compras.mjs` gera o `relatorio_compra_venda_saldo_empresa.asp`
**sem** a opção `sem_movimentacao`. Nesse modo o ERP só lista produto que **se movimentou** na
janela (vendeu nos 60 dias ou entrou no ano). Produto com saldo que não girou **não vem**, e o
saldo dele some. Nos produtos que vinham, o saldo batia **100%** com o ERP (conferido produto a
produto contra o `snapshot.json` do pipeline de estoque, que usa o catálogo inteiro).

Tamanho medido em 16/09: **10.892 produtos, ~208 mil un (72% do saldo das 4 lojas)** fora da tela;
nas marcas da curva, ~24.500 un. CBB L1: 239 na tela × 352 no ERP (23 dos 58 produtos invisíveis).
Pior: era exatamente o estoque **que não gira** — o que o plano de queima (Excesso/Morto) precisa ver.

**Correção:** 2ª passada por loja em `coleta_compras.mjs` (`coletaSaldoParadoLoja` +
`mesclarSaldoParado`) com `sem_movimentacao` **e** `saldo_positivo` ligados (só quem tem saldo — o
catálogo inteiro são 56 mil linhas por loja). O merge só acrescenta códigos que a 1ª passada não
trouxe; quem já veio mantém seus números. Espera o evento `load` da navegação (método do coletor
de estoque) — contar linhas "até parar de crescer" já entregou relatório truncado em silêncio.
Se a 2ª passada falhar 2x, publica com a 1ª (como antes) e grava `_saldo_parado_completo:{Lx:false}`
no `compras_raw.json`.

⚠️ **Efeito colateral esperado:** entre as unidades que passam a aparecer, **372 produtos da L4 têm
saldo exatamente 10** (3.720 un) e 762 da L1 têm saldo 1 — assinatura do balanço "AJUSTE" de
junho (negativos viraram 10/1, ver memória `balanco_ajuste_custo_medio_corrompido`). É saldo que o
ERP realmente tem; vai inflar Excesso/Morto até o inventário ser corrigido. Não foi escondido de
propósito: esconder faria o dashboard divergir do ERP de novo.

**Tela:** o Athila também leu a **sugestão de compra** (31) do shampoo 203384 como estoque
(ERP 13 — e a tela mostrava 13 corretamente, na coluna ao lado). As colunas agora são
"Estoque no ERP" (cabeçalho azul) e "🛒 Comprar (sugestão)" (cabeçalho e célula em rosa, com ícone).

## 2026-09-08b — Blue Cosmetics → Widi Care + 2 correções no cálculo de sobra

Athila apontou a **NF 32617 como Widi Care em L4**. Confirmada a marca, corrigida a loja: é **L3**
(Casa da Beleza Itaituba). Fornecedor **BLUE COSMETICS COMERCIO E DISTRIBUIDORA** (CNPJ
37527683000220), R$10.353, 348 un, 48 itens — **100% Widi Care** (linha Juba).

Causa de nunca ter casado: **40 dos 48 itens escrevem "- WD -"** na descrição, só 8 escrevem
"WIDI CARE". A NF era **partida em silêncio** — 48 un iam para a marca e 300 un ficavam órfãs.
E a Blue Cosmetics é o **fornecedor histórico da marca**: R$84.539 em notas lançadas no ano,
nunca mapeado. Mapeado por CNPJ + nome, e adicionada a keyword `\bWD\b` — verificado que em todo
o cadastro do ERP `\bWD\b` só aparece na Widi Care (66 produtos). ⚠️ "JUBA" **não** serve de
keyword: colide com JUBARTE (Kamaleão, 8 produtos) e JUJUBA (Dabelle, Nati, Boca Rosa).

### Correção 1 — sobra vinda do TRÂNSITO não é estoque morto
Assim que a NF entrou, L3 Widi Care virou **MORTO com 651 dias** — mas a loja tem só 30 un
(53 dias); os 651 vinham das 348 un **a caminho**. Agora, quando a faixa daria Excesso/Morto mas
o saldo da LOJA sozinho cobre menos de 180 dias, o status vira **RECEM**: o excesso é do pedido,
não da prateleira, e a ação é segurar/cancelar com o fornecedor, não queimar.

### Correção 2 — venda zero zerava o excesso
`excesso_un`/`excesso_loja_un` tinham `if vd > 0 else 0`, ou seja: mercadoria que **não gira
nada** — o pior caso possível — reportava excesso 0 e sumia do plano de queima. Removido o
guard; agora venda zero com saldo parado conta 100% do saldo como excesso.

Plano de queima após as correções: **5.260 un paradas na loja**. Maiores: L4 Santa Clara 1.664 ·
L5 Otimo 534 · L5 ProBelle 458 · L5 Santa Clara 411 · L3 ProBelle 379.

## 2026-09-08 — Prohall (M.D.BOSO) + correção do status "Morto" falso

**Prohall = 1107** (Athila informou), fornecedor **M.D.BOSO COMERCIO DE COSMETICOS LTDA**
(CNPJ 24815160000319). Motivou: NF 7629 L1, R$13.290, 20 itens — todos com "PROHALL" na
descrição. Mapeado em `marca_ids` (1107), `fornecedor_marcas` por **CNPJ** (pendente) **e por
nome** `"BOSO COMERCIO DE COSMETICOS"` (nota lançada não traz CNPJ), `marca_keywords`
(`PROHALL`, `PRO HALL`) e **curva B em L1 e L5**.

Ao investigar apareceram **4 NFes do Boso**, não 1 — e em duas lojas:
· L1 R$13.290 (318 un) + L5 R$4.428 (90 un) = compra, `VENDA MERCAD CONTRIB`, CFOP 6102
· L1 R$2.982 (726 un) + L5 R$1.005 (228 un) = **bonificação**, CFOP 6910 → corretamente
  excluídas de compras/trânsito pela regra `EXCL_NAT_RE`/`EXCL_CFOP` que já existia.
⚠️ Nota de negócio: chegam **954 un de bonificação contra 408 un compradas**. O dashboard só
conta as 408 no trânsito, então o estoque físico que vai entrar é ~2,5× o que ele mostra.

### Correção — "Morto" falso quando não há mercadoria nenhuma
`classifica_cobertura()` mandava para MORTO tudo com cobertura no sentinela 9999 (= sem venda no
período). Mas "morto" pressupõe mercadoria **parada**, e 8 linhas não tinham mercadoria alguma:
L3 Gama/Depilflax/Mirra/Vizzela/MQ/Mutari e L5 Japinha estavam com saldo 0, trânsito 0 e venda 0
— a loja simplesmente não trabalha a marca —, e L1 Prohall era uma **primeira compra a caminho**.
Poluíam o plano de queima com marcas sem nada para queimar. Agora, quando não há venda:

| saldo na loja | trânsito | status |
|---|---|---|
| 0 | 0 | **SEM_ESTOQUE** — a loja não trabalha a marca |
| 0 | > 0 | **RECEM** — 1ª compra a caminho |
| > 0 | qualquer | **MORTO** — mercadoria parada de verdade |

Novo filtro "Sem estoque" no dashboard. `classifica()` no HTML espelha a regra do Python.

## 2026-08-27 — Palloma Broquini → Natum + Hair Extrattus (fornecedor multi-marca)

Athila informou: fornecedor **PALLOMA BROQUINI PINTO** (fantasia N.B. Cosméticos, Dores do Rio
Preto-ES, **CNPJ 34167246000174**) distribui DUAS marcas: **Natum** e **Hair Extrattus**.

As marcas **já estavam mapeadas** (marca_ids Natum=[10] / Hair Extrattus=[929]; curva nas 4 lojas;
keywords NATUM / HAIR EXTRATTUS / EXTRATTUS). A classificação por descrição já funcionava (as NFes
trazem o nome da marca em cada item). Faltava só formalizar o fornecedor + fechar 1 lacuna:

- **`fornecedor_marcas.json`** `por_cnpj`: `"34167246000174": "Natum+Hair Extrattus"` (multi-marca,
  resolve por keyword — item vira Natum ou Hair Extrattus pela descrição).
- **`marca_keywords.json`** Hair Extrattus: **+`"MORTE ESCANDALOSA"`** — o item
  `KIT MORTE ESCANDALOSA SH/CONDIC 800HAIR 1 L HA` vem com descrição TRUNCADA (termina em "HA", sem
  "EXTRATTUS"), escapava do keyword. Motivou: NF 48 L1 ficava 732/744 un; com o keyword fechou 744/744.

Motivou: NFes 42/43/44 (trânsito) + 46 (Natum) / 48 (Hair Extrattus) lançadas L1.
Reconciliação após rebuild: `curva NÃO refletida: 0`, Palloma 100% em "ok" (NF 46 Natum 528,
NF 48 Hair Extrattus 744). Sem recoleta (mudança só de de-para; rebuild aplicou sobre o raw atual).

## 2026-08-20 — 4 prestadores de serviço excluídos + Wella (Tibia)

**Exclusão definitiva — fornecedores de SERVIÇO, não revenda** (confirmado pelo Athila):
E DA COSTA OLIVEIRA (18096398000177) · POSTO BRIGADEIRO (13972473000100) ·
G J DE MELO JUNIOR (06120989000153) · P. GONCALVES DE LIMA (08116338000549).
Três já estavam em `_ignorar_no_dashboard.por_nome_substring`; **só E DA COSTA OLIVEIRA
faltava** (era o do banner: L1 NF 772, 393 un).

Criado o campo **`por_cnpj` dentro de `_ignorar_no_dashboard`** — antes o bloco só tinha
`por_nome_substring`. `fornecedor_ignorado(nome, cnpj=None)` (build_dashboard.py) e
`is_ignorado(nome, cnpj=None)` (reconcilia_transito.py) agora leem os dois, e o CNPJ é passado
nos pontos que têm a informação (NFe pendente). Motivo: o CNPJ é chave estável, o nome varia de
grafia entre a API de pendentes e o relatório de notas lançadas. **Os dois campos continuam
necessários** — o relatório de notas lançadas não traz CNPJ, só o nome com prefixo numérico.

**Wella (910) — fornecedor DISTRIBUIDORA DE COSMETICOS TIBIA**, informado pelo Athila (NF 50,
L1, R$12.834, lançada 10/08). O CNPJ (58564841000292) já estava em `por_cnpj`, mas faltava o
**nome** (`"COSMETICOS TIBIA" → "Wella"`) — sem ele a nota lançada não era atribuída e os
R$12.834 não entravam em `compras_mensais_rs`. Adicionados também `marca_keywords.json`
(`Wella: ["WELLA"]`) e **curva B em L1** (única loja com evidência de compra).
Código 910 confirmado no ERP por consulta headless ao relatório de saldo.

Resultado pós-recoleta: **28 produtos** no grupo WELLA, saldo 61 un em L1, e os **R$12.834,46
entraram em `compras_mensais_rs['L1']['8']`**. Cobertura sai como "sem venda" porque `vendas_60d`
= 0 — marca recém-chegada, ainda sem giro; normal e esperado.
(Na primeira checagem, com o `compras_raw` de 19/08, o grupo WELLA não existia no relatório de
saldo e cheguei a registrar a ressalva do padrão Japinha — os produtos foram taggeados no ERP
entre 19 e 24/08, então a ressalva não se aplica.)

## 2026-08-21 — Wella (código de marca; Sebastian é Wella)
NF 50 (L1 Altamira) do fornecedor **Distribuidora de Cosméticos Tibia** (CNPJ 58564841000292) — 27 itens Wella (Fusion, Invigo) + Sebastian (Sebast Novo Oil). Aparecia como "Tibia / marca não mapeada".
- `marca_ids.json`: **Wella=910** (Athila informou).
- `fornecedor_marcas.json`: `por_cnpj["58564841000292"]="Wella"`. Athila confirmou que **Sebastian é Wella** — mapeia tudo junto.


## 2026-08-20 — BTH e Kamaleão (código de marca p/ precificação L3)
As duas chegaram em Itaituba (L3) e apareciam SEM "preço atual" na precificação porque faltava o código de marca.
- `marca_ids.json`: **BTH=443** · **Kamaleao=944** (Athila informou).
- `fornecedor_marcas.json`: `por_cnpj["27206583000168"]="BTH"` (fornecedor "Ado Administradora de Marcas", NF 3404 — NF 100% BTH/Brotherhood). Kamaleão já estava mapeado (KAMALEAO COLOR / CNPJ 31768865000126).
- Descoberta: BTH e Kamaleão JÁ estão precificados no ERP com o MESMO preço em Altamira e Itaituba (não era 1ª vez). Gerado `.txt` de referência (preços de Altamira) p/ os itens NOVOS (frascos ROUXINOL/IGUANA/PAVÃO=50,06; sachês novos=31,00; KIT AURA ROUGE e Gel Cola 500g ficaram fora, sem referência).


## 2026-08-19 — Auditoria de cobertura: faixas de sobra, chegada recente, histórico e de-para
Athila auditou o dashboard e apontou 7 defeitos. O que mudou:

**1. Faixas de Excesso e Morto** (`build_dashboard.py` `FAIXAS`/`classifica_cobertura`,
`dashboard_compras.html` `STATUS`/`classifica`). Antes só existia falta (Crítico &lt;60 /
Atenção 60–90 / OK &gt;90) — marca com 400 dias vinha VERDE como "OK" e o dashboard **nunca
enxergava sobra**. Agora: OK 90–180 · **Excesso 180–360** · **Morto &gt;360**. Novo KPI
"Excesso / Morto" e campo `excesso_un` (unidades acima de 180 dias) = base do plano de queima.
Hoje: 38 marca×loja em sobra, ~5.000 un.

**2. "Chegou agora"** (`historico_entregas[*].recem_chegou`, faixa `RECEM`). A cobertura
divide saldo NOVO por venda VELHA: uma marca que recebeu dentro da janela de 60 dias aparece
com cobertura inflada. Ex.: Nathydras L1 recebeu 508 un e marcava 786 dias. Marcas com entrada
nos últimos 60 dias ganham selo azul "chegou agora" e **não são classificadas como sobra** até
o giro pós-chegada aparecer. 44 marca×loja nessa situação.

**3. "sem histórico — 1º pedido" em TODAS as curva S** — bug real. `janelaPedido()` e
`calcularPrazoMedio()` liam `DATA.chegadas_mes`, que é uma **janela de 45 dias**: qualquer marca
cuja última entrega tivesse mais de 45 dias caía no fallback de primeiro pedido. Criado
`historico_entregas` (marca×loja, **ano inteiro**: última entrega, prazo médio, nº de entregas,
un recebidas em 60d), consumido pelo front. Caiu de **33 → 3** (as 3 restantes — ProBelle,
Felps e Japinha em L5 — realmente não têm entrega no ano).

**4. Santa Clara — lixas** (`EXCLUIR_PRODUTOS` em `build_dashboard.py`). Copiado o tratamento do
dashboard de VENDAS (`coleta_top_marcas.mjs`): produtos `\bLIXA` saem da marca, porque são
comprados em pacote e saem por unidade (troco de loja) e o ERP carrega milhares de unidades
inexistentes. Cobertura: **L1 827→259d · L4 561→407d · L5 203→94d** (L3 já estava em 97d).
⚠️ L4 continua alto: sobra saldo fantasma em códigos antigos que NÃO são lixa (ex.
"CLIPS PLAS CAB REFIL S CLARA" com 2.930 un) — isso é inventário, não dashboard.

**5. De-para de marcas duplicadas** (`ALIASES`). Varredura de grupos ERP parecidos com marcas da
curva encontrou **NATHY** separado de **NATHYDRAS** — 819 un de saldo invisíveis (L1 487, L4 180,
L5 117, L3 35). Também **LIZZ**→Lizze (grafia truncada, poucas un). Apice/Apse **já estava
resolvido** desde antes (alias existente, funcionando). Sobre L'Oréal, ver a nota abaixo.

**6. Elseve entrou na curva B (L3/L5).** Tem grupo próprio no ERP e saldo, mas não estava em
`curva_marcas.json` — cobertura nunca era lida.

**7. README** reescrito: dizia que a coleta "usa o Chrome MCP (sessão do seu Chrome principal)",
contrariando a regra nº 1 do CLAUDE.md. Agora documenta Playwright headless + perfil persistente
+ Keychain, o comando único `atualizar_compras.sh`, as faixas novas e o remédio do zumbi
`chrome-headless-shell`.

### Nota — L'Oréal NÃO estava "colado numa marca só"
Investigado: no ERP os grupos **já são separados**. `LOREAL` contém só L'Oréal **Professionnel**
(Absolut Repair, Serie Expert, Curl Expression, Nutrioil, Vitamino Color), fornecedores FOCO
(R$14.052) + Bortman (R$5.429) = **R$19.481**, e **está** na curva B nas 4 lojas — a cobertura é
lida (L4 990 dias, hoje marcada "chegou agora"). O lado **Paris** são outros grupos: `ELSEVE`
(R$1.623) e `GARNIER` (R$339), via Okajima — Elseve entrou na curva agora, Garnier tem 9 un e
ficou de fora. O gasto de Okajima (R$15.387) é majoritariamente **não-L'Oréal**: Risque 19%,
Colorama 18%, OX 11%, Elseve 11%, Garnier 2% e **39% (R$6.063) em produtos sem grupo de marca no
saldo do ERP** — esse é o valor realmente sem leitura, e a causa é cadastro no ERP, não de-para.

## 2026-08-07 — Loreal (novo fornecedor FOCO)
Athila informou: **FOCO DISTRIBUICAO E LOGISTICA LTDA = marca Loreal (código 387 no ERP)**. A marca
já estava 100% mapeada (`marca_ids.json` Loreal=[387], curva B nas 4 lojas, fornecedor BORTMAN E CIA
já apontando p/ Loreal) — faltava só o fornecedor novo.
- `fornecedor_marcas.json`: `por_nome_substring["FOCO DISTRIBUICAO E LOGISTICA"]="Loreal"`.
- Reconciliação após recoleta: 🔴 curva NÃO refletida = 0; chegada nova **L4 Loreal R$8461** (NF do FOCO já resolvida com marca).

## 2026-08-04 — Franca Plus (multi-marca) + keywords viram FONTE ÚNICA
Franca Plus (CNPJ 56927323000180) = distribuidora multi-marca **Nathydras + Varcare**. Motivada pela
precificação: a NF 926 L1 (R$18k, 59 itens) precisava ter a marca de CADA item detectada p/ puxar
preço do ERP e a margem certa.
- `fornecedor_marcas.json`: `por_cnpj["56927323000180"]="Varcare+Nathydras"` + `por_nome_substring["FRANCA PLUS"]` idem (padrão multi-marca com '+', igual Colorama+Elseve).
- **`BRAND_KEYWORDS` saiu de dentro do `build_dashboard.py` para `marca_keywords.json` (fonte ÚNICA, 55 marcas).** Agora `build_dashboard.py`, `reconcilia_transito.py` E o coletor de precificação `coleta_precificacao.mjs` leem do MESMO arquivo. **Editar SÓ o JSON** (chaves com `_` ignoradas; termos com `\b` são regex). Rebuild offline idêntico ao anterior (fora timestamp); reconcilia OK, Franca fora de "sem marca".
- Termos novos em `marca_keywords.json` p/ produtos Franca que as keywords não cobriam: Nathydras += `MATIZADOR ALHO`,`MASCARA MATIZADORA ALHO`; Varcare += `AMINOFLUID`,`S.O.S. AMINO`,`SOS AMINO`.
- `marca_ids.json` já tinha Varcare=249, Nathydras=885; curva já tinha os dois.
Precificação (repo dashboard-equipe): a marca de cada item é resolvida no coletor — 1º pelo relatório
de preços do ERP (fonte da verdade, já traz o preço atual), 2º por descrição (produto novo ainda sem
preço no ERP). NF 926: 39/41 resolvidos (2 restantes = embalagem: CAIXA KIT MSA, BOBINA SHRINK).

## 2026-08-04c — Bauny (código informado pelo Athila)
Athila informou: **Bauny = marca 1078 no ERP**, fornecedor **FFE E FRAIHA DISTRIBUIDORA LTDA**
(CNPJ 45998443000151). Estava caindo no banner "trânsito sem marca" com 4 NFes pendentes
(5071/5072 em L3, 5078/5079 em L5). Mapeado:
- `marca_ids["Bauny"] = [1078]`
- `fornecedor_marcas.por_cnpj["45998443000151"] = "Bauny"` + `BRAND_KEYWORDS['Bauny']=['BAUNY']`
  (redundância proposital: **100% dos itens das 4 NFes já trazem "BAUNY" na descrição**, então a
  keyword sozinha resolveria; o CNPJ cobre eventual item futuro sem a marca no nome).
- `curva_marcas.json`: **curva B nas 4 lojas** — diferente dos casos anteriores de hoje (onde
  restringi às lojas com evidência de compra), aqui a marca **já tinha estoque nas 4** (L1 21,
  L3 19, L4 14, L5 50 produtos no ERP), ou seja, todas já vendem Bauny.

Pós-rebuild: 124 produtos consolidados, 4 sugestões de compra geradas (L1 28un, L3 17un, L4 7un,
L5 25un), trânsito refletido em L3 (258un) e L5 (252un). Banner caiu de 11 para 9 itens.
Rebuild offline (compras_raw.json das 13:42), sem re-raspar o Microvix.

## 2026-08-04b — Becorel→Igora, Franca Plus (keywords), Mundial (linhas infantis), Okajima (resíduo)
Athila apontou que Franca, Becorel, Mundial e Okajima continuavam no banner "trânsito sem marca"
mesmo já tendo tido entradas anteriores — ou seja, a marca era conhecida e o mapeamento é que
faltava. Todos os 4 eram o MESMO tipo de falha: a marca existe e já tem histórico, mas a
**descrição da NFe pendente não traz o nome da marca** (usa abreviação ou nome de linha), e o
fornecedor ou não estava mapeado ou é multi-marca. Corrigidos:

- **Becorel** ("BECOREL BELEZA COMERCIO DE COSMETICOS") → **Igora**. Fornecedor especializado, todas
  as 4 notas lançadas do histórico batem 100% no grupo IGORA ROYAL do ERP. A descrição pendente
  abrevia para **"I. ROYAL 1-0 60ML"**, que NÃO casa com o keyword `IGORA` — por isso ficava órfã
  apesar de Igora já ser curva A nas 4 lojas. Resolvido por
  `fornecedor_marcas.por_nome_substring["BECOREL"]="Igora"`. Recuperou 3 NFes (L1 142968 R$6005,
  L4 142995 R$5930, L5 142977 R$3784, L3 142900 R$2572).
- **Franca Plus** → keywords de linha de produto para o split **Nathydras/Varcare** (curva B
  adicionada na entrada anterior de hoje). A NFe pendente descreve só a linha, sem a marca:
  `Nathydras` = ALHO THERAPY / MASCARA-SHAMPOO-SELANTE-CONDICIONADOR ALHO / MATIZADORA ACAI;
  `Varcare` = S.O.S. INVERSOR / S.O.S. MOISTURE / LISO PERFEITO / NUTRITION / HUMECTANT COMPLEX.
  Keywords conferidas contra o cadastro real do ERP. NF 932 (L3, 824un) e 931 (L5, 336un) saíram
  do banner — resta só embalagem (BOBINA SHRINK 36un, CAIXA KIT MSA 12un), que é insumo, não revenda.
- **Mundial Distribuidora** (multi-marca Impala + Mundial) → keywords para as linhas licenciadas e
  infantis que não trazem "MUNDIAL" na descrição: `TIRESMALT` (removedor; mesmo prefixo de EAN
  7896111 dos Impala = mesmo fabricante), `KIT BARBIE`, `KIT HOT WHEELS`, `GIZ PARA COLORIR`,
  `INFANTIL BARBIE`, `KIT INFANTIL MAQUIAGEM`, `KIT INFANTIL BRILHO LABIAL`. ⚠️ As duas últimas
  são levemente ambíguas — algumas variantes de personagem (FROZEN-maquiagem, MOANA-brilho) estão
  no grupo IMPALA no ERP, a maioria em MUNDIAL; optei pela maioria. `Impala` vem ANTES de `Mundial`
  no dict, então qualquer descrição com "IMPALA" literal continua ganhando. Resolveu NFs 771795
  (L3), 771796 (L4), 771741 (L5) — restam 6un de um conjunto Barbie ambíguo.
- **Okajima** (multi-marca) → o grosso já casava em Risque/Colorama; o resíduo eram 28un de
  **desodorante Tabu** e **Bozzano**, marcas que não compramos para curva. Adicionadas como
  **rótulo-only** (`BRAND_KEYWORDS` + `_marcas_sem_cadastro_erp`, padrão Elseve): são reconhecidas
  e param de cair em "sem marca", mas não geram sugestão de compra. NFs 1183612 e 1213501 (L3) limpas.

Pós-rebuild: banner caiu de 19 para 11 itens; reconciliação `curva NÃO refletida: 0`,
`sem marca: 5` (só os 3 fornecedores realmente novos + o que já estava pendente de decisão).
Rebuild offline (compras_raw.json das 13:42), sem re-raspar o Microvix.

**Continuam pendentes de decisão do Athila:** Ado Administradora de Marcas (→Brotherhood, marca já
existe no ERP mas falta o código), JF Comercio (necessaires sem GTIN, SKU novo), FOCO Distribuição
(LP Curl Expression), FFE e Fraiha (linha Bauny), A M Gomes Import (bolsas), além dos 3 da entrada
anterior (DVT, Nova Chance/Cor e Charme, Fabio Porto).

## 2026-08-04 — Nathydras/Varcare, Inoar, Raavi, Maria Margarida, Real Love (notas JÁ LANÇADAS sem marca)
Athila pediu auditoria: marcas em "trânsito sem classificação" cujo produto já tinha CHEGADO e a
NFe já estava lançada no ERP (não era mais problema de trânsito pendente — era `attribute_nota()`
em `build_dashboard.py` retornando `[]` silenciosamente, então a NF simplesmente não contava em
`compras_mensais_rs`). Descoberto rodando um cruzamento do código interno ERP (`c` de cada item da
nota lançada) contra `saldos_raw.json` completo (todas as ~300 marcas por loja, não só as
curva-tracked) — alta confiança porque o código interno pós-lançamento é o MESMO espaço de ID
usado no relatório de saldo. 14 notas de 2026 caíram nesse buraco; 5 fornecedores resolvidos:

- **Franca Plus** (fornecedor "FRANCA PLUS COMERCIO DE COSMETICOS LTDA") → **split multi-marca
  Nathydras + Varcare** (linha capilar "Alho"/"S.O.S.", descrições NÃO trazem o nome da marca).
  `marca_ids.json` já tinha os códigos (Varcare=249, Nathydras=885, anotados 26/07 como "split
  pendente"); faltava só a curva. Adicionado **curva B em L1, L3, L5** (evidência de compra: NF
  822/823 lançadas L1 mar/2026; NF 932/931 ainda pendentes em trânsito L3/L5 — sem evidência em
  L4, não adicionei lá). NÃO mapeei fornecedor→marca única (é multi-marca) — a atribuição correta
  passa a ser 100% por código ERP (`codigo_to_marca`), que só funciona depois que a nota é
  LANÇADA. As 2 NFs ainda pendentes (932 L3, 931 L5) continuam no banner "sem marca" até chegarem
  e serem lançadas — isso é esperado, não é bug.
- **Alekosmetica** ("ALEKOSMETICA COM.DE COSMETICOS LTDA") → **Inoar**. Código ERP descoberto
  headless: **347**. `marca_ids["Inoar"]=[347]`, curva B em L3 (única loja com histórico: NF 70845
  R$5905 + NF 70899 R$736, jan/2026). `fornecedor_marcas.por_nome_substring["ALEKOSMETICA"]="Inoar"`.
- **DEDC** ("DEDC - DISTRIB DO ESPIRITO SANTO DE COSMETICOS EIRELI") → **Raavi**. Código ERP: **386**.
  `marca_ids["Raavi"]=[386]`, curva B em L3 (NF 46100 R$4167, mar/2026, 100% do valor bateu por
  código). `fornecedor_marcas.por_nome_substring["DEDC - DISTRIB DO ESPIRITO SANTO"]="Raavi"`.
- **C & D Comercio** ("C & D COMERCIO DE COSMETICOS VESTUARIOS E ACESSORIOS LTDA") → **Maria
  Margarida**. Código ERP: **1101**. `marca_ids["Maria Margarida"]=[1101]`, curva B em L5 (NF
  39616 R$5787, jan/2026). `fornecedor_marcas.por_nome_substring["C & D COMERCIO DE COSMETICOS"]="Maria Margarida"`.
- **Real Love** ("REAL LOVE COSMETICOS E ACESSORIO") → **Real Love** (marca com o mesmo nome do
  fornecedor). Código ERP: **362**. `marca_ids["Real Love"]=[362]`, curva B em L4 e L5 (NF 48780
  L4 R$598 + NF 49031 L5 R$892, mar/2026). `fornecedor_marcas.por_nome_substring["REAL LOVE COSMETICOS"]="Real Love"`.

Pós-rebuild: os 4 fornecedores de marca única saíram completamente da lista de "notas sem marca";
Franca Plus lançada (L1) também resolveu — apareceu em `compute_diff.py` como chegada nova
"L1 Nathydras R$18006". Reconciliação de trânsito (pendentes) segue OK (curva não refletida = 0).

**Ficaram PENDENTES de decisão (não mapeei — baixa confiança ou categoria ambígua):**
- **DVT Comercio** ("DVT COMERCIO, IMPORTACAO E EXPORTACAO LTDA") — só ~9% do valor da NF 371607
  (L1, jan/2026) bateu com uma marca conhecida (Talge). Nota: DVT já está mapeado por CNPJ
  (`07439329000100`→Talge, 13/07/2026) mas esse mapeamento só vale para NFes PENDENTES (que têm
  CNPJ na XML); notas já LANÇADAS não carregam CNPJ, só o nome do fornecedor — por isso o fallback
  de nota lançada não pega. Precisa decidir: DVT vende só Talge (aí falta o substring de nome) ou
  é fornecedor multi-marca (aí o 9% é o correto e o resto é outra coisa)?
- **Nova Chance Variedades** e **Cor e Charme** → candidato "King Bolsas" (bolsas/acessórios,
  100% do valor bate por código). Não mapeei porque não está claro se é revenda de cosmético
  (deveria virar marca/curva) ou categoria a excluir do dashboard (`_ignorar_no_dashboard`).
- **Fabio Porto do Nascimento** → candidato "Phallebeuty", só ~50-75% do valor bate. Fornecedor
  provavelmente multi-marca; precisaria de keyword de descrição por produto, não fornecedor único.


## 2026-07-26 — Impala + CBB (fornecedores novos, NFes de 21–24/07)
Três fornecedores caíram no banner "sem marca" com as entradas da semana. Mapeados 2 de 3:
- **Impala** (esmaltes) — forn **MUNDIAL DISTRIBUIDORA** (CNPJ 12744404000500), multimarca. NFs 771795 (L3, 1.716un), 771796 (L4, 2.646un), 771741 (L5, 723un) são 100% "ESMALTE IMPALA...". `marca_ids["Impala"]=[22]` + `BRAND_KEYWORDS['Impala']=['IMPALA']`. NÃO mapeei o fornecedor MUNDIAL (multimarca; a keyword resolve estas NFes e evita atribuir errado outras marcas da Mundial). Impala saiu do banner. **Curva: B nas 4 lojas** (definido pelo Athila 26/07 — volume ~5k un). Agora reflete como curva OK e gera sugestão de reposição.
- **CBB** — forn **CBB INDUSTRIA E COMERCIO** (CNPJ 33468006000147), marca-única. NF 2681 (L3, 306un). A marca CBB já existia (`marca_ids[1104]`, curva nas 4 lojas, keyword `\bCBB\b`), mas as descrições dos produtos NÃO trazem "CBB" (são "CONDICIONADOR NUTRY HOURSE", "MÁSCARA CAPILAR DE VERNIZ"...), então adicionei `por_cnpj["33468006000147"]="CBB"` — fallback do fornecedor marca-única. NF 2681 entrou como curva OK.
- **Varcare (249) + Nathydras (885)** — forn **FRANCA PLUS** (CNPJ 56927323000180), multimarca. Códigos registrados em `marca_ids`, mas **mapeamento de detecção PENDENTE**: as descrições da NF 932/931 são por LINHA de produto ("ALHO THERAPY", "S.O.S.", "NUTRITION", "LISO PERFEITO") e não carregam os nomes das marcas — só um "KIT NATHYDRAS" explícito. Preciso que o Athila diga qual linha é Varcare e qual é Nathydras antes de mapear (evitar atribuição errada). NF 932/931 seguem no banner até lá.
Rebuild offline (compras_raw.json 26/07 09:15), sem re-raspar Microvix. Sem-marca 8→4 (sobram Franca×2, Ado, JF).

## 2026-07-23 — Depilflax (faltava p/ a PRECIFICAÇÃO)
Marca **Depilflax** (fornecedor **Maystar Cosmética do Brasil**, CNPJ `11384984000178`, cód. forn.
ERP 1032). No dashboard de **Compras** já estava OK (curva A em L1/L3/L4, saldos coletados por nome).
O buraco era só na **precificação**: a NF 41124 (L1, lançada 22/07, R$7.950,34, 31 itens de cera/
depilatório) **não aparecia p/ precificar** porque o coletor descarta NF sem marca mapeada
(`coleta_precificacao.mjs` linha 449 `if(!marcaForn) continue`) e a Maystar não estava em
`fornecedor_marcas.json`. Mudanças:
- `marca_ids.json`: `"Depilflax": [957]` (código do grupo de Marca no ERP; confirmado — o relatório
  de preços filtrado por 957 retornou 78 produtos e casou 31/31 itens da NF por EAN).
- `fornecedor_marcas.json`: `por_cnpj["11384984000178"]="Depilflax"` + `por_nome_substring["MAYSTAR
  COSMETICA"]="Depilflax"` (redundância CNPJ+nome).
NÃO mexi em `curva_marcas.json`/`BRAND_KEYWORDS` (Compras já mapeada; descrições já contêm
"DEPILFLAX"). Re-rodei só o coletor de **precificação** (headless) → NF 41124 entrou no L1 com os 31
itens, custo e preço atual do ERP completos. Config lida do disco pelo cron; publicação afeta só
`precificacao_dados.json` (repo dashboard-equipe).

## 2026-07-14 — Adesivos de Unha (rótulo-only)
Fornecedor pessoa-física **Marcelo Ribeiro da Silva** = adesivos para unhas (revenda avulsa,
sem grupo de Marca no ERP). Antes estava em `_transito_sem_marca_ok` (genérico, suprimido do
banner). O usuário pediu para ESPECIFICAR. Mudanças em `fornecedor_marcas.json`:
- `por_nome_substring["MARCELO RIBEIRO DA SILVA"] = "Adesivos de Unha"` (novo rótulo).
- removido de `_transito_sem_marca_ok.por_nome_substring` (lista ficou vazia).
- "Adesivos de Unha" adicionado a `_marcas_sem_cadastro_erp.marcas` (rótulo-only: aparece em
  "Chegadas do mês", NÃO vira sugestão de compra por não ter grupo de Marca no ERP).
NÃO alterei `marca_ids.json` nem `curva_marcas.json` (não há grupo no ERP). Motivo: NF 61 (L3,
29/06, 272 un) caía no banner "trânsito sem marca". Pós-rebuild: `sem marca: 0`, NF 61 aparece
como `['Adesivos de Unha']` (fora de curva = só rótulo). Rebuild offline (compras_raw.json 08:57),
sem re-raspar o Microvix.

## 2026-07-06 — Truss (fornecedor novo)
`fornecedor_marcas.json`: adicionado `por_cnpj["41282461000181"] = "Truss"` (BROKER CARAJAS
DISTRIBUIDORA LTDA). Truss já existia em `marca_ids.json` (código 376) e na curva — só faltava
esse fornecedor específico. Motivo: NF 14275 (loja L4, 20 produtos, todos Truss por descrição)
tinha dado entrada no ERP mas não aparecia na tela de precificação (dashboard-equipe) por falta de
marca mapeada ao fornecedor. Confirmado por descrição de produto (100% "TRUSS ...").

## 2026-07-13 — Talge (fornecedor novo)
`fornecedor_marcas.json`: `por_cnpj["07439329000100"] = "Talge"` (DVT COMERCIO IMPORTACAO E
EXPORTACAO LTDA). `marca_ids.json`: `Talge = [243]` (código informado pelo usuário). Motivo:
NF 371607 (L1, 15 produtos, R$2.772) lançada 13/07 não aparecia na precificação por falta de
mapeamento. Após mapear: 15/15 preços associados.

## 2026-10-16 — Vizzela (maquiagem)
- **marca_ids.json**: Vizzela=[1100] (Athila informou o código do ERP).
- **fornecedor_marcas.json** (por_cnpj): 48952018000110 "LM JOAO PESSOA DISTRIBUIDORA DE COSMETICOS LTDA" -> Vizzela.
- Motivo: NFs de precificação L3 15355/15356 e L5 15321/15322 entraram como "marca não mapeada" (base líquida matte, corretivo, pó, batom, lápis — maquiagem Vizzela; algumas linhas "PROVADOR"=tester). Após mapear, preço atual casou (L3 44/72, L5 43/66 do relatório da marca 1100). Só p/ precificação — não adicionado à curva de Compras (sem curva definida pelo Athila).

## 2026-10-16 — MULTI BAG (uso interno)
- **fornecedor_marcas.json** (por_cnpj): 06126316000100 "MULTI BAG IND. E COM. DE PLASTICOS LTDA" -> MultiBag (marca já em _uso_interno.marcas). Sacola/embalagem, não-revenda → sai do dashboard de precificação (NF L1 12875 estava como "marca não mapeada"). Athila: "uso interno, ignora".

## 2026-10-16 — Mari Maria (1072) e Damia (927)
- **marca_ids.json**: Mari Maria=[1072], Damia=[927] (Athila informou os códigos do ERP).
- **fornecedor_marcas.json** (por_cnpj): 25249077000120 "MARI MARIA COSMETICOS LTDA" -> Mari Maria; 46098775000142 "DAMIA ACESSORIOS LTDA" -> Damia.
- Motivo: NFs de precificação como "marca não mapeada" (Mari Maria L5 20367; Damia L1 6422 e L5 6423). Só p/ precificação (sem curva de Compras definida).

## 2026-10-16 — Bellkit (422)
- **marca_ids.json**: Bellkit=[422] (Athila informou; grupo único no ERP que engloba BELKIT + NEW HAIR + SWISS BEAUTY do fornecedor BRK).
- **fornecedor_marcas.json** (por_cnpj): 11761463000192 "BRK LABORATORIOS LTDA" -> Bellkit.
- Motivo: NF precificação L4 22028 "marca não mapeada" (romaneio pedido 23067, R$3.894,61; custo da NFe já batia 100% o romaneio — não subfaturada). Multi-marca sob 1 código, então só CNPJ basta (sem keyword). Só p/ precificação.

## 2026-10-19 — Dermachem (947)
- **marca_ids.json**: Dermachem=[947] (Athila informou).
- **fornecedor_marcas.json** (por_cnpj): 01140700000144 "PROLINK INDUSTRIA QUIMICA LTDA" -> Dermachem.
- Motivo: NF precificação L4 165681 "marca não mapeada" (57 itens). Só p/ precificação.

## 2026-10-23 — Face Beautiful (979)
- **marca_ids.json**: Face Beautiful=[979] (Athila informou; grupo único no ERP do fornecedor Fortaleza da Maquiagem / Grupo Raotes — engloba Face Beautiful/Lovely/JUPXT/BeautyLoo/You Se Me).
- **fornecedor_marcas.json** (por_cnpj): 58137453000144 "FORTALEZA DA MAQUIAGEM DISTRIB DE COSMET E ACESSORIOS LTDA" -> Face Beautiful.
- Motivo: NF precificação L5 10309 subfaturada (20% do real; multiplicador_custo=5 em precificacao_ajustes_nf.json) + marca não mapeada. Só p/ precificação.

## 2026-10-27 — Magic Color (861)
- **VLS COMERCIO ATACADISTA DE COSMETICOS LTDA** (CNPJ 35602918000195) → **Magic Color**, código ERP **861**.
- Motivo: NF **1790** entrou na L5 em 27/10 como *marca não mapeada* no dashboard de precificação; Athila informou a marca/código.
- Alterações: `marca_ids.json` (Magic Color=[861]) + `fornecedor_marcas.json` `por_cnpj`.

## 2026-10-30 — Alyne (962)
- **CIGEL INDUSTRIAL LTDA** (CNPJ 03773027000105) → **Alyne**, código ERP **962**.
- Motivo: NF **83763** entrou na L1 (R$ 12.876, 66 itens) como *marca não mapeada* no dashboard de precificação; Athila informou.
- Alterações: `marca_ids.json` (Alyne=[962]) + `fornecedor_marcas.json` `por_cnpj`.

## 2026-11-16 — MQ (930)
- **MCR PROFESSIONAL COMERCIO DE ARTIGOS DE TOUCADOR LTDA** (CNPJ 24742869000250) → **MQ**, código ERP **930**.
- Motivo: NF **27473** entrou na L1 (R$ 12.126, 13 itens) como *marca não mapeada* no dashboard de precificação; Athila informou.
- Alterações: `marca_ids.json` (MQ=[930]) + `fornecedor_marcas.json` `por_cnpj`.

## 2026-11-26 — AMMO Beauty (855)
- **EAP COMERCIO, DISTRIBUICAO, IMP. E EXP. DE COSMETICOS LTDA** (CNPJ 25086167000148) → **AMMO Beauty**, código ERP **855**.
- Motivo: NFs 39341 (L1), 39338 (L4) e 38799 (L5) entraram como *marca não mapeada* no dashboard de precificação; Athila informou.
- Alterações: `marca_ids.json` (AMMO Beauty=[855]) + `fornecedor_marcas.json` `por_cnpj`.

## 2026-12-03 — Distribuidora Litoral (rótulo, sem código ERP)
- **DISTRIBUIDORA LITORAL COSMETICOS LTDA** (CNPJ 40879591000133) → rótulo **"Distribuidora Litoral"** (o próprio nome do fornecedor como marca).
- Decisão do Athila ("pode deixar o nome da distribuidora"): só tira o badge de *marca não mapeada*; **NÃO** tem código no ERP, então o dashboard mostra só o preço SUGERIDO (sem "preço atual"). NFs 17829 (L3) + 17822 (L4) + 18164 (L5).
- Alteração: `fornecedor_marcas.json` `por_cnpj` apenas. NÃO entra em `marca_ids.json`.

## 2026-12-03b — Lucky Girl (rótulo, sem código ERP)
- **LUCKY GIRL IMPORTACAO E EXPORTACAO DE BOLSAS EIRELI** (CNPJ 31820894000190) → rótulo **"Lucky Girl"** (o próprio nome do fornecedor como marca).
- Decisão do Athila ("deixa o nome"): só tira o badge de *marca não mapeada*; **NÃO** tem código no ERP, então o dashboard mostra só o preço SUGERIDO. NF 5349 (L4).
- Alteração: `fornecedor_marcas.json` `por_cnpj` apenas. NÃO entra em `marca_ids.json`.

## 2026-12-15 — FOCO Distribuição vira multi-marca
- `fornecedor_marcas.json` por_nome_substring: `FOCO DISTRIBUICAO E LOGISTICA` passou de `Loreal` para `Loreal+Itallian+Vizella+Medicube`.
- Motivo: FOCO entregou mercadoria Itallian (PV Itallian 933.884 → MissBeleza Santarém, PED 190472/DI 2233), além de Vizella e Medicube. Com marca única, a precificação rotulava a NF inteira como Loreal e puxava preço atual errado; multi-marca resolve item a item pelo EAN/ref no relatório de cada marca.
- Loreal (387) e Itallian (162) já em marca_ids. **Vizella e Medicube pendentes de código de marca do ERP** — adicionar em marca_ids para fecharem o preço atual.

## 2026-12-15 — Vizella e Medicube cadastradas (marca_ids)
- `marca_ids.json`: `Vizella` → [1100], `Medicube` → [921] (códigos de marca do ERP, informados pelo Athila).
- Ambas distribuídas pelo FOCO Distribuição (já no `+` multi-marca). Agora puxam preço atual no relatório de preços do ERP.

## 2026-12-15 — correção grafia Vizzela
- Grafia correta é **Vizzela** (2 Z) = código 1100, que já existia no marca_ids. Removida a duplicata "Vizella" que eu havia criado.
- `fornecedor_marcas.json` FOCO: `Loreal+Itallian+Vizzela+Medicube`.
- Medicube = 921 (confirmado pelo Athila). Observação: cache antigo de marcas trazia 921="DERMA CHEM" — a confirmar na lista fresca do ERP se foi renomeado.
