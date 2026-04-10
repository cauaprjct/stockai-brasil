# 🤝 Contribuindo para o StockAI Brasil

Obrigado pelo interesse em contribuir com o projeto! Aqui estão algumas guidelines para manter a qualidade e consistência do código.

## 🚀 Começando

1. Fork o repositório
2. Clone seu fork: `git clone https://github.com/SEU_USUARIO/stockai-brasil.git`
3. Crie uma branch para sua feature: `git checkout -b feature/nome-da-feature`

## 📐 Padrões de Código

### Formatação

Usamos **black** para formatação automática:

```bash
black src/ tests/ app.py
```

### Linting

Usamos **flake8** para análise estática:

```bash
flake8 src/ tests/ app.py --max-line-length=120 --ignore=E501,W503
```

### Type Hints

Todas as funções públicas devem ter type hints:

```python
def calculate_sma(series: pd.Series, window: int) -> pd.Series:
    """Calcula a Simple Moving Average."""
    ...
```

### Docstrings

Todas as funções públicas devem ter docstrings no formato:

```python
def minha_funcao(arg: str) -> int:
    """Descrição curta da função.

    Args:
        arg: Descrição do argumento.

    Returns:
        Descrição do valor retornado.
    """
```

## 🧪 Testes

- Todo novo código deve ter testes unitários correspondentes
- Tests ficam em `tests/` seguindo a convenção `test_<modulo>.py`
- Use classes de teste: `class TestMinhaClasse:`
- Execute todos os testes antes de submeter:

```bash
pytest tests/ -v
```

## 📝 Commits

Seguiemos o padrão [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` nova funcionalidade
- `fix:` correção de bug
- `docs:` mudanças na documentação
- `test:` adicionar ou modificar testes
- `refactor:` refatoração de código
- `chore:` mudanças de configuração/tooling

Exemplo: `feat: adicionar indicador de volume relativo`

## 🔀 Pull Requests

1. Atualize seu fork com as mudanças mais recentes da `main`
2. Certifique-se de que todos os testes passam
3. Certifique-se de que black e flake8 estão limpos
4. Descreva suas mudanças no PR
5. Aguarde revisão

## 💡 Ideias para Contribuições

- [ ] Novos indicadores técnicos (Ichimoku, Stochastic, ADX)
- [ ] Modelos de ML (Random Forest, LSTM, XGBoost)
- [ ] Backtesting de estratégias
- [ ] Alertas de preço (email, Telegram)
- [ ] Análise de sentimento de notícias (NLP)
- [ ] Exportar dados para CSV/Excel
- [ ] Dark/Light mode toggle
- [ ] Tradução para inglês

## ❓ Dúvidas?

Abra uma [issue](https://github.com/SEU_USUARIO/stockai-brasil/issues) com sua pergunta.

---

Obrigado por contribuir! 🎉
