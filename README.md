# 📉 Monitor de Preços

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Testes com pytest](https://img.shields.io/badge/testes-pytest-0A9EDC?logo=pytest&logoColor=white)
![Interface](https://img.shields.io/badge/interface-linha%20de%20comando-4D4D4D)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-16A34A)](LICENSE)

Ferramenta de linha de comando em **Python** que acompanha o preço de produtos em lojas online, guarda o histórico, gera gráficos e **avisa quando o preço cai abaixo do valor que você quer pagar**.

![Terminal mostrando a consulta de preços e o alerta de queda](demonstracao.svg)

<sub>Saída real do programa, com uma loja fictícia.</sub>

## Sumário

- [Teste em 1 minuto](#teste-em-1-minuto)
- [O que ele faz](#o-que-ele-faz)
- [Como o preço é encontrado](#como-o-preço-é-encontrado)
- [Tecnologias](#tecnologias)
- [Instalação](#instalação)
- [Como usar](#como-usar)
- [Alerta por e-mail (opcional)](#alerta-por-e-mail-opcional)
- [Rodando todos os dias automaticamente](#rodando-todos-os-dias-automaticamente-windows)
- [Testes](#testes)
- [Estrutura](#estrutura)
- [Uso responsável](#uso-responsável)
- [Problemas comuns](#problemas-comuns)
- [Próximos passos](#próximos-passos)
- [Como contribuir](#como-contribuir)
- [Licença](#licença)

## Teste em 1 minuto

Depois da [instalação](#instalação), rode os comandos abaixo. Eles usam o [Books to Scrape](https://books.toscrape.com/), um site criado para praticar esse tipo de consulta:

```bash
python monitor.py adicionar "Livro" "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html" --alvo 60 --seletor ".product_main .price_color"
python monitor.py listar
```

Como o livro custa menos que o alvo, o alerta 🔔 aparece na hora. O preço do site está em libras, mas o monitor sempre mostra os valores como R$.

## O que ele faz

- Descobre o preço automaticamente na página do produto
- Guarda o histórico de preços em CSV
- Mostra a variação desde a última consulta (▲ / ▼)
- Gera um gráfico da evolução do preço com a linha do preço alvo
- Compara todos os produtos em um só gráfico, pela variação em %
- Avisa no terminal e, opcionalmente, **por e-mail** quando o preço chega no alvo
- Pode rodar sozinho todos os dias, com o Agendador de Tarefas do Windows ou o cron no Linux/Mac

Exemplo de gráfico, com dados fictícios:

![Gráfico com a evolução do preço e a linha do preço alvo](produto_exemplo.png)

## Como o preço é encontrado

A maioria das lojas coloca os dados do produto na página de um jeito padronizado para o Google ler. O monitor tenta, nesta ordem:

1. **Seletor CSS** informado por você (para lojas que precisam de ajuste manual)
2. **JSON-LD** (`schema.org/Product`), usado pela maioria dos e-commerces
3. **Meta tags** de preço (`product:price:amount`, `og:price:amount`, `itemprop="price"`)

Ele também entende os formatos de preço brasileiro e internacional: `R$ 1.299,90`, `1,299.90`, `49,90`…

## Tecnologias

- Python 3.10+
- [Requests](https://requests.readthedocs.io/) para baixar as páginas
- [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/) para ler o HTML
- [Matplotlib](https://matplotlib.org/) para os gráficos
- [pytest](https://pytest.org/) para os testes automatizados

## Instalação

```bash
git clone https://github.com/menguevtr/monitor-de-precos.git
cd monitor-de-precos
python -m venv .venv
.venv\Scripts\activate        # no Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
```

## Como usar

```bash
# Começar a monitorar um produto (o alvo é o preço que você quer pagar)
python monitor.py adicionar "Fone JBL" "https://www.loja.com.br/fone-jbl" --alvo 199.90

# Ver os produtos monitorados
python monitor.py listar

# Consultar os preços agora (é este comando que você agenda)
python monitor.py verificar

# Gerar o gráfico do produto de id 1 (salvo em dados/graficos/)
python monitor.py grafico 1

# Comparar todos os produtos em um gráfico só (ou escolher: grafico 1 3)
python monitor.py grafico

# Parar de monitorar
python monitor.py remover 1
```

Exemplo de saída:

```
ID  PRODUTO                                  ATUAL         MENOR          ALVO
------------------------------------------------------------------------------
1   Fone JBL                             R$ 219,90     R$ 209,90     R$ 199,90
2   Teclado mecânico                     R$ 189,90     R$ 189,90     R$ 199,90 🔔
```

### Quando a loja não é reconhecida

Se aparecer “Não encontrei o preço nesta página”, informe onde o preço está com um seletor CSS:

1. Abra a página do produto no navegador
2. Clique com o botão direito no preço → **Inspecionar**
3. Veja a classe do elemento (por exemplo `<span class="price-final">`)
4. Use `--seletor`:

```bash
python monitor.py adicionar "Livro" "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html" --alvo 60 --seletor ".product_main .price_color"
```

> Algumas lojas grandes bloqueiam acessos automáticos ou carregam o preço com JavaScript. Nesses casos o monitor pode não conseguir ler o preço.

## Alerta por e-mail (opcional)

O e-mail usa variáveis de ambiente, assim nenhuma senha fica salva no código. Com Gmail, crie uma **senha de app** em [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords) e configure no PowerShell:

```powershell
setx ALERTA_EMAIL_REMETENTE "seuemail@gmail.com"
setx ALERTA_EMAIL_SENHA "sua-senha-de-app"
setx ALERTA_EMAIL_DESTINO "seuemail@gmail.com"
```

Feche e abra o terminal de novo para as variáveis valerem.

No Linux ou Mac, coloque no `~/.bashrc` (ou `~/.zshrc`):

```bash
export ALERTA_EMAIL_REMETENTE="seuemail@gmail.com"
export ALERTA_EMAIL_SENHA="sua-senha-de-app"
export ALERTA_EMAIL_DESTINO="seuemail@gmail.com"
```

**Outro provedor de e-mail?** Por padrão o envio usa o Gmail (`smtp.gmail.com`, porta `465` com SSL). Para usar outro, defina também `ALERTA_EMAIL_SERVIDOR` e `ALERTA_EMAIL_PORTA`. O monitor conecta direto com SSL, então o servidor precisa aceitar SSL nessa porta (normalmente a 465); servidores que só aceitam STARTTLS na porta 587 não funcionam.

Se as três variáveis principais não estiverem definidas, o alerta aparece só no terminal.

## Rodando todos os dias automaticamente (Windows)

Crie uma tarefa no Agendador de Tarefas que roda o `verificar` todo dia às 9h (ajuste os caminhos para a pasta do projeto):

```powershell
schtasks /create /sc daily /st 09:00 /tn "Monitor de Precos" /tr "C:\caminho\monitor-de-precos\.venv\Scripts\python.exe C:\caminho\monitor-de-precos\monitor.py verificar"
```

### No Linux ou Mac (cron)

Abra o agendador com `crontab -e` e adicione a linha abaixo para rodar todo dia às 9h (ajuste o caminho):

```bash
0 9 * * * cd /caminho/monitor-de-precos && mkdir -p dados && .venv/bin/python monitor.py verificar >> dados/verificar.log 2>&1
```

O `>> dados/verificar.log` guarda a saída de cada execução, assim dá para conferir depois se deu tudo certo. Para receber o alerta fora do terminal, configure o [e-mail](#alerta-por-e-mail-opcional); o cron não carrega o `~/.bashrc`, então coloque as variáveis no início da linha (`ALERTA_EMAIL_REMETENTE=... ALERTA_EMAIL_SENHA=... ALERTA_EMAIL_DESTINO=... .venv/bin/python monitor.py verificar`) ou num arquivo carregado pelo cron.

## Testes

```bash
python -m pytest
```

Os testes cobrem a conversão de preços, a extração por JSON-LD, meta tags e seletor CSS, a regra dos alertas, o histórico e a geração do gráfico. Nenhum teste acessa a internet.

## Estrutura

```
monitor-de-precos/
├── monitor.py            # comandos de linha (adicionar, listar, verificar…)
├── precos/
│   ├── extrator.py       # baixa a página e encontra o preço
│   ├── armazenamento.py  # produtos (JSON) e histórico (CSV)
│   ├── alertas.py        # alerta no terminal e por e-mail
│   └── grafico.py        # gráfico do histórico
├── tests/
│   ├── conftest.py       # deixa os testes importarem o projeto
│   ├── test_extrator.py  # conversão e extração de preços
│   └── test_monitor.py   # alertas, histórico e gráfico
├── exemplo_grafico.py    # gera um gráfico de exemplo com dados fictícios
├── produto_exemplo.png   # gráfico de exemplo deste README
├── demonstracao.svg      # terminal mostrado no topo deste README
├── requirements.txt      # dependências
├── LICENSE               # licença MIT
└── dados/                # criada ao usar (não vai para o GitHub)
```

## Uso responsável

Use para acompanhar poucos produtos, com consultas espaçadas (uma ou duas vezes por dia), e respeite os termos de uso de cada site. O monitor espera alguns segundos entre uma loja e outra para não sobrecarregar os servidores.

## Problemas comuns

| Mensagem | O que fazer |
|---|---|
| `Não encontrei o preço nesta página` | A loja não usa JSON-LD nem meta tags de preço. Informe um seletor CSS com `--seletor` (veja [Quando a loja não é reconhecida](#quando-a-loja-não-é-reconhecida)). |
| `Erro ao acessar a página: 403 ...` | A loja bloqueou o acesso automático. Tente mais tarde ou monitore o produto em outra loja. |
| `Ainda não há histórico para esse produto` | O gráfico precisa de pelo menos uma consulta. Rode `python monitor.py verificar` antes de `grafico`. |
| `Esse produto já está sendo monitorado` | Essa URL já foi adicionada. Use `python monitor.py listar` para ver o id dela. |
| `Não consegui enviar o e-mail` | Confira as variáveis de ambiente. No Gmail, use uma **senha de app** (a senha normal da conta não funciona) e reabra o terminal depois do `setx`. |

## Próximos passos

- [ ] Alerta pelo Telegram
- [ ] Suporte a páginas que carregam o preço com JavaScript (Playwright)
- [ ] Interface web com Streamlit
- [ ] Rodar na nuvem com GitHub Actions

## Como contribuir

Achou uma loja que não funciona ou teve uma ideia? [Abra uma issue](https://github.com/menguevtr/monitor-de-precos/issues) com o link do produto e a mensagem que apareceu. Para mudar o código, rode `python -m pytest` antes de abrir o pull request.

Se o projeto foi útil para você, deixe uma ⭐ para ajudar outras pessoas a encontrarem ele.

## Licença

Este projeto usa a [licença MIT](LICENSE): você pode usar, copiar e modificar o código, desde que mantenha o aviso de autoria.

---

Feito por [Vitor Dorneles](https://github.com/menguevtr) · [LinkedIn](https://www.linkedin.com/in/vitor-mengue-dorneles/)
