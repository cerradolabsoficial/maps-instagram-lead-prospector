# Maps + Instagram Lead Prospector (Agent Skill — v2.0)

Skill reutilizável para agentes de IA (**Antigravity**, **Claude Code**, **Codex CLI** e compatíveis com Agent Skills) que automatiza a **coleta, deduplicação, triagem e geração opcional de fila de envio personalizada** a partir do **Google Maps + Instagram**, com **descarte cedo** de perfis parados, auditoria de status do site, ritmo humanizado, modo 100% somente leitura e checkpoints incrementais em CSV.

> **100% genérica e personalizável:** esta skill não vem presa a nenhuma cidade, região, nicho, marca ou lista preenchida. Quem baixar define o próprio nicho, cidades-alvo, lista opcional de exclusão e (se quiser) o estilo das mensagens de abordagem.

---

## Novidades da v2.0

- **Descarte cedo (`parado` > 90 dias):** abre apenas o 1º post não fixado; se tiver mais de 90 dias, registra os dados já visíveis na tela (telefone, WhatsApp, site, data do último post e observação de porte) e **não abre o 2º nem o 3º post** — reduzindo ~60% dos cliques em perfis inativos.
- **Sinais de saúde do site na pré-triagem:** ao buscar o `@` pelos sites oficiais (fora do Instagram), registra alertas de site fora do ar, erro 404/500, DNS/SSL quebrado ou domínio desconectado na coluna `observacao`.
- **Saída opcional em 2 arquivos:** além do CSV completo da coleta (`coleta-*.csv`), gera e audita automaticamente a fila pronta para envio (`fila-envio-*.csv`) com roteamento automático de canal (`whatsapp` vs. `direct`) e validação de regras de mensagem (contagem de palavras, zero emojis/links/preços/frases proibidas).
- **CLI Python v2.0 (`scripts/prospect_helper.py`):** novos subcomandos `build-queue` e `validate-queue`, 100% personalizáveis por flags e sem dependências externas.

---

## O que a skill faz

1. **Validação de login no Instagram** (aguarda 90 segundos para login manual em conta secundária de pesquisa — nunca na conta comercial principal).
2. **Descoberta no Google Maps** em aba separada, coletando dados públicos comerciais (nome, categoria, nota, avaliações, telefone e site).
3. **Deduplicação local + auditoria de site + descoberta de `@` fora do Instagram** antes de abrir qualquer perfil — economizando cota de sessão e revelando ganchos comerciais.
4. **Inspeção somente leitura no Instagram** com regras rígidas de segurança:
   - Pausas aleatórias de **10 a 25 segundos** entre perfis;
   - Pausas longas aleatórias de **3 a 5 minutos** sem nenhuma atividade a cada **10 a 20 minutos** de trabalho;
   - **Descarte cedo** em perfis `parado` (> 90 dias);
   - Teto de **30 perfis por sessão**;
   - Ritmo diário em blocos (**Bloco 1:** 2 sessões com 30–60 min entre elas → **intervalo de 3 a 4 horas** → **Bloco 2:** 2 sessões);
   - Parada imediata em qualquer aviso de atividade incomum, captcha ou bloqueio.
5. **Checkpoints incrementais e validação final** via `scripts/prospect_helper.py`.
6. *(Opcional)* **Fila de envio personalizada (`fila-envio-*.csv`)** com roteamento `whatsapp` / `direct` e auditoria automática de mensagens.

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
- **Python 3.8+** (apenas biblioteca padrão — zero `pip install`).
- **Google Chrome** com depuração remota habilitada (`chrome://inspect/#remote-debugging`).
- Uma **conta secundária de pesquisa no Instagram** (nunca use a conta oficial da sua empresa).

---

## Como personalizar e usar

1. Copie [`templates/BRIEFING-template.md`](./templates/BRIEFING-template.md) para o seu workspace e preencha:
   - Seu **nicho / sub-nichos** e **termos de busca**;
   - Sua **região / cidades-alvo** (recomendado 2 a 4 cidades-polo por lote);
   - Meta de leads `ok` (padrão: `30`);
   - *(Opcional)* Regras de mensagem, apresentação do remetente e prefixo de ID se quiser gerar também a `fila-envio-*.csv`.
2. *(Opcional)* Se já tiver leads prospectados para pular, crie seu `ja-prospectados.csv` seguindo o cabeçalho de [`templates/ja-prospectados.example.csv`](./templates/ja-prospectados.example.csv).
3. Peça ao seu agente para rodar a skill `maps-instagram-lead-prospector` usando o seu briefing.

---

## Estrutura do repositório

```text
maps-instagram-lead-prospector/
├── SKILL.md                               # Instruções completas da skill (v2.0)
├── README.md                              # Documentação, instalação e exemplos CLI
├── install-skill.sh                       # Instalador de symlink (~/.agents/skills e ~/.claude/skills)
├── scripts/
│   └── prospect_helper.py                 # CLI Python (check, append, validate, build-queue, validate-queue)
├── templates/
│   ├── BRIEFING-template.md               # Modelo em branco personalizável (v2.0)
│   ├── ja-prospectados.example.csv        # Modelo vazio de lista de exclusão
│   └── messages.example.json              # Exemplo de JSON de mensagens para build-queue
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

# 3. Validar esquema, formatação e zero duplicidade da coleta completa
python3 scripts/prospect_helper.py validate coleta-nicho-2026-12-06.csv --exclude ja-prospectados.csv

# 4. (Opcional) Gerar e auditar a fila de envio (whatsapp vs. direct) a partir dos leads "ok"
python3 scripts/prospect_helper.py build-queue \
  coleta-nicho-2026-12-06.csv \
  messages.json \
  fila-envio-nicho-2026-12-06.csv \
  --id-prefix LD --start-id 1 --status pendente \
  --min-words 40 --max-words 70 \
  --whatsapp-intro "Aqui é Ana, da Agencia Modelo."

# 5. (Opcional) Validar uma fila de envio já existente
python3 scripts/prospect_helper.py validate-queue fila-envio-nicho-2026-12-06.csv \
  --min-words 40 --max-words 70 \
  --whatsapp-intro "Aqui é Ana, da Agencia Modelo."
```

> Flags extras úteis: `--country-code <DDI>` (padrão `55`), `--allow-landline-wa` (aceita fixo com `wa.me/` explícito na bio como `whatsapp`), `--allow-emojis` (desativa bloqueio de emojis).

---

## Schemas dos CSVs

**Arquivo A (`coleta-*.csv` — 22 colunas):**
```text
empresa,nicho,cidade,categoria_maps,nota_google,avaliacoes_google,telefone_maps,site,instagram,nome_perfil,bio,seguidores,posts,whatsapp_bio,post1_data,post1_legenda,post2_data,post2_legenda,post3_data,post3_legenda,triagem,observacao
```

**Arquivo B opcional (`fila-envio-*.csv` — 10 colunas):**
```text
id,empresa,nicho,canal,contato,cidade,mensagem,status,enviado_em,observacao
```

## Licença

[MIT](./LICENSE)
