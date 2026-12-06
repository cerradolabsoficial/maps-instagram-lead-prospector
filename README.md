# Maps + Instagram Lead Prospector (Agent Skill)

Skill reutilizável para agentes de IA (**Antigravity**, **Claude Code**, **Codex CLI** e compatíveis com Agent Skills) que automatiza a **coleta, deduplicação, triagem e organização de dados públicos de empresas** a partir do **Google Maps + Instagram**, com ritmo humanizado, modo 100% somente leitura e checkpoints incrementais em CSV.

> **100% personalizável:** esta skill não vem presa a nenhuma cidade, região, nicho ou lista preenchida. Quem baixar define o próprio nicho, as cidades-alvo e (opcionalmente) sua lista de empresas já prospectadas.

---

## O que a skill faz

1. **Validação de login no Instagram** (aguarda 90 segundos para login manual em conta secundária de pesquisa — nunca na conta comercial principal).
2. **Descoberta no Google Maps** em aba separada, coletando dados públicos comerciais (nome, categoria, nota, avaliações, telefone e site).
3. **Deduplicação local + descoberta de `@` fora do Instagram** (via sites oficiais e busca no Google) antes de abrir qualquer perfil — economizando a cota da sessão.
4. **Inspeção somente leitura no Instagram** com regras rígidas de segurança:
   - Pausas aleatórias de **10 a 25 segundos** entre perfis;
   - Pausas longas aleatórias de **3 a 5 minutos** sem nenhuma atividade a cada **10 a 20 minutos** de trabalho;
   - Teto de **30 perfis por sessão**;
   - Ritmo diário em blocos (**Bloco 1:** 2 sessões com 30–60 min entre elas → **intervalo de 3 a 4 horas** → **Bloco 2:** 2 sessões);
   - Parada imediata em qualquer aviso de atividade incomum, captcha ou bloqueio.
5. **Triagem padronizada** nos 3 posts mais recentes não fixados e sem reposts (`ok`, `pouco_ativo`, `parado`, `privado`, `nao_existe`, `fora_da_regiao`, `pessoal`, `grande`).
6. **Checkpoints incrementais e validação final** via script Python sem dependências externas (`scripts/prospect_helper.py`).

---

## Instalação

### Opção 1 — Script local (Antigravity, Codex e Claude Code)
```bash
git clone https://github.com/cerradolabsoficial/maps-instagram-lead-prospector.git
cd maps-instagram-lead-prospector
chmod +x install-skill.sh
./install-skill.sh
```

### Opção 2 — Via `npx skills`
```bash
npx skills add cerradolabsoficial/maps-instagram-lead-prospector
```

### Pré-requisitos
- **Python 3.8+** (usa apenas a biblioteca padrão — não precisa de `pip install`).
- **Google Chrome** com depuração remota habilitada (`chrome://inspect/#remote-debugging`) para o agente navegar.
- Uma **conta secundária de pesquisa no Instagram** (nunca use a conta oficial da sua empresa).

---

## Como personalizar e usar

1. Copie [`templates/BRIEFING-template.md`](./templates/BRIEFING-template.md) para o seu workspace e preencha:
   - Seu **nicho** e **termos de busca**;
   - Sua **região / cidades-alvo** (recomendado fatiar 2 a 4 cidades-polo por lote);
   - Quantidade desejada de leads `ok` (padrão: `30`).
2. *(Opcional)* Se você já possui leads prospectados para ignorar, crie um arquivo `ja-prospectados.csv` seguindo o cabeçalho de [`templates/ja-prospectados.example.csv`](./templates/ja-prospectados.example.csv).
3. Peça ao seu agente para executar a skill `maps-instagram-lead-prospector` informando o nicho e as cidades desejadas.

---

## Estrutura do repositório

```text
maps-instagram-lead-prospector/
├── SKILL.md                               # Instruções completas da skill (frontmatter + procedimento)
├── README.md                              # Documentação e guia de instalação
├── install-skill.sh                       # Instalador de symlink para ~/.agents/skills e ~/.claude/skills
├── scripts/
│   └── prospect_helper.py                 # CLI Python (check, append, validate) — stdlib only
├── templates/
│   ├── BRIEFING-template.md               # Modelo em branco para personalizar nicho e região
│   └── ja-prospectados.example.csv        # Modelo vazio de lista de exclusão
├── .gitignore                             # Protege listas reais contra commit acidental
└── LICENSE                                # Licença MIT
```

---

## Uso direto do helper (`scripts/prospect_helper.py`)

```bash
# 1. Deduplicar candidatos antes de abrir o Instagram
python3 scripts/prospect_helper.py check candidatos.json --exclude ja-prospectados.csv

# 2. Salvar checkpoint (normaliza @, telefones e legendas <= 300 chars)
python3 scripts/prospect_helper.py append minilote.json coleta-nicho-2026-12-06.csv --exclude ja-prospectados.csv

# 3. Validar esquema, formatação e zero duplicidade do CSV final
python3 scripts/prospect_helper.py validate coleta-nicho-2026-12-06.csv --exclude ja-prospectados.csv
```

> Use `--country-code <DDI>` caso queira normalizar telefones fora do Brasil (padrão: `55`).

---

## Colunas do CSV gerado

```text
empresa,nicho,cidade,categoria_maps,nota_google,avaliacoes_google,telefone_maps,site,instagram,nome_perfil,bio,seguidores,posts,whatsapp_bio,post1_data,post1_legenda,post2_data,post2_legenda,post3_data,post3_legenda,triagem,observacao
```

## Licença

[MIT](./LICENSE)
