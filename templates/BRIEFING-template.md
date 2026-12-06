# Briefing: Coleta de Leads (Modelo Personalizável)

Preencha os campos abaixo antes de iniciar a coleta com a skill `maps-instagram-lead-prospector`.

## Sobre a sua empresa (opcional — contexto para triagem)
- **Empresa / Agência:** `[Nome da sua empresa]`
- **Serviço oferecido:** `[ex.: marketing digital, tráfego pago, sites, consultoria B2B]`
- **Perfil comercial principal (NUNCA usar na pesquisa):** `@[seu_perfil_principal]`
- **Perfil secundário de pesquisa no Instagram:** `@[seu_perfil_secundario]`

## Arquivos opcionais
- `ja-prospectados.csv`: lista de empresas já prospectadas para pular automaticamente (veja o modelo vazio em `templates/ja-prospectados.example.csv`).

## Parâmetros do lote (preencha a cada pedido)

| Parâmetro | Valor |
|---|---|
| Nicho | `[ex.: energia solar, clínicas odontológicas, imobiliárias, fornecedores B2B]` |
| Região / Cidades | `[Defina sua região — recomende 2 a 4 cidades-polo por lote, ex.: Cidade A - UF, Cidade B - UF]` |
| Quantidade | `30` leads **novos** e aprovados com triagem `ok` |
| Termos de busca | `[6 a 10 termos do nicho para busca no Google Maps]` |

## Regras operacionais (padrão da skill)
- **Somente leitura** (nunca curtir, seguir, comentar, mandar DM ou preencher formulários).
- **Instagram:** máx. **30 perfis por sessão**, pausas aleatórias de **10 a 25 segundos** entre perfis e pausa longa aleatória de **3 a 5 minutos** a cada **10 a 20 minutos** de trabalho.
- **Ritmo diário (máx. 4 sessões/dia):** Bloco 1 (2 sessões com pausa de 30–60 min entre elas) → intervalo de **3 a 4 horas** → Bloco 2 (2 sessões com pausa de 30–60 min entre elas).
- **Checkpoints:** salvar no CSV a cada 5 a 10 perfis analisados.
- **Parada imediata:** em qualquer aviso de atividade incomum, captcha ou bloqueio, parar na hora e salvar o que já foi coletado.
