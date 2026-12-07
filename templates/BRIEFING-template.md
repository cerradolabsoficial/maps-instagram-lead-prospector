# Briefing de Prospecção (Modelo Personalizável — v2.0)

Preencha os campos abaixo antes de rodar a skill `maps-instagram-lead-prospector`. Tudo aqui é personalizável conforme o seu negócio, nicho, região e fluxo comercial.

## 1. Sobre a sua empresa (contexto para triagem e mensagens)
- **Empresa / Agência:** `[Nome da sua empresa]`
- **Cidade sede:** `[Sua cidade - UF]`
- **Serviço oferecido:** `[ex.: marketing digital, tráfego pago, sites, automação, consultoria B2B]`
- **Perfil comercial principal (NUNCA usar na pesquisa):** `@[seu_perfil_principal]`
- **Perfil secundário de pesquisa no Instagram:** `@[seu_perfil_secundario]`

## 2. Parâmetros do lote

| Parâmetro | Valor |
|---|---|
| Nicho / Sub-nichos | `[ex.: energia solar, clínicas odontológicas, imobiliárias, logística B2B]` |
| Região / Cidades prioritárias | `[Defina 2 a 4 cidades-polo por lote, ex.: Cidade A - UF, Cidade B - UF]` |
| Participação mínima na região prioritária | `[ex.: >= 70% na região principal; completar com região secundária só se faltar]` |
| Meta de leads `ok` | `[ex.: 30 a 40]` |
| Termos de busca (Google Maps) | `[6 a 10 termos do nicho]` |
| Lista de exclusão (opcional) | `ja-prospectados.csv` *(veja modelo vazio em `templates/ja-prospectados.example.csv`)* |

## 3. Descarte cedo e auditoria de site
- **Descarte cedo (`parado`):** abra apenas o **1º post não fixado**. Se tiver mais de **90 dias**, classifique como `parado`, salve apenas os dados já visíveis na tela (nome, `@`, bio, seguidores, telefone, WhatsApp da bio, site, data desse post e 1 linha de observação) e **não abra o 2º nem o 3º post**.
- **Saúde do site:** ao visitar os sites oficiais para localizar o Instagram, anote alertas na coluna `observacao` (site fora do ar, erro 404/500, DNS quebrado, domínio expirado, link do Instagram quebrado).

## 4. Saída (1 ou 2 arquivos)
- **Arquivo A (obrigatório):** `coleta-<nicho>-<AAAA-MM-DD>.csv` — todos os analisados (inclusive descartados), para histórico e deduplicação.
- **Arquivo B (opcional — fila de envio):** `fila-envio-<nicho>-<AAAA-MM-DD>.csv` — somente os `ok`, pronto para disparo:
  - **Prefixo e início do ID:** `[ex.: LD01]`
  - **Status inicial:** `pendente`
  - **Regra de canal:** celular válido na bio ou no Maps → `whatsapp`; sem celular → `direct` *(opcional: definir se fixo com link `wa.me/` explícito também entra como `whatsapp`)*

## 5. Regras da mensagem (preencha só se quiser gerar o Arquivo B)
- **Abertura:** `Oi, pessoal da <Empresa>!`
  - No WhatsApp, acrescentar: `[ex.: Aqui é [Seu Nome], da [Sua Empresa], em [Cidade].]`
  - No direct, omitir a apresentação (já sai do seu perfil).
- **Gancho:** `Vi uma postagem de vocês sobre <tema real do post>.` *(Nunca escrever "na última postagem". Se os posts não tiverem legenda, usar `Vi o perfil de vocês: <o que fazem, onde>.`)*
- **Comentário:** 1 frase curta e verdadeira sobre por que aquilo importa para o cliente deles (sem bajulação).
- **Pergunta final (1 só):** escolha entre perguntas consultivas sobre atendimento/captação digital.
- **Tamanho:** `40 a 70 palavras`, português natural, sem emoji, sem link, sem preço, sem oferta direta, sem crítica ao perfil na mensagem (alertas vão para `observacao`).

### Exemplos de mensagem no seu tom (substitua pelos seus)
- **Direct:** `Oi, pessoal da [Empresa]! Vi uma postagem de vocês sobre [tema real]. [Comentário curto e verdadeiro]. Uma curiosidade: hoje os pedidos de orçamento chegam mais por indicação ou pelo Instagram?`
- **WhatsApp:** `Oi, pessoal da [Empresa]! Aqui é [Seu Nome], da [Sua Empresa]. Vi uma postagem de vocês sobre [tema real]. [Comentário curto e verdadeiro]. Uma curiosidade: quando chega pedido pelo Instagram, quem responde, e quanto tempo leva em média?`
