# QuizEduca 🧠

[![CI](https://github.com/SEU-USUARIO/quizeduca/actions/workflows/ci.yml/badge.svg)](https://github.com/SEU-USUARIO/quizeduca/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Flask](https://img.shields.io/badge/flask-3.1-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)

**Aprender é o melhor jogo!** Plataforma web gratuita de quizzes educativos para crianças e adolescentes, desenvolvida em Python + Flask + SQLite como Projeto de Extensão III do curso de Engenharia de Software (Universidade Veiga de Almeida).

O projeto se relaciona ao **ODS 4 – Educação de Qualidade** (principal) e ao **ODS 10 – Redução das Desigualdades** (complementar): uma ferramenta gratuita, responsiva e sem cadastro, para revisão de conteúdos escolares com retorno imediato.

> ⚠️ **Protótipo acadêmico (MVP).** Adequado para demonstração e piloto controlado, não para produção. Veja [Limitações](#limitações).

## Funcionalidades

**Para quem responde (sem login, sem coleta de dados pessoais)**
- Escolha de categorias e quizzes
- Perguntas de múltipla escolha com barra de progresso
- Correção automática, pontuação e revisão das respostas
- Interface responsiva (computador, tablet e celular)

**Para administradores (professores / equipe)**
- Login protegido
- Cadastro de categorias, quizzes e perguntas
- Exclusão de categorias e quizzes

Três categorias de demonstração (Matemática, Ciências, Geografia) são criadas automaticamente na primeira execução.

## Como executar

Requisitos: Python 3.10+ e pip.

```bash
git clone https://github.com/SEU-USUARIO/quizeduca.git
cd quizeduca

python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows:     .venv\Scripts\activate

pip install -r requirements.txt
python app.py
```

Acesse <http://127.0.0.1:5000>.

Área administrativa: <http://127.0.0.1:5000/admin/login>
Credenciais **apenas para teste local**: `admin` / `admin123`.

### Configuração (variáveis de ambiente)

Veja [`.env.example`](.env.example).

| Variável | Descrição |
|---|---|
| `SECRET_KEY` | Chave de sessão. **Obrigatório trocar** fora do ambiente local. |
| `ADMIN_USER` | Usuário do painel (padrão `admin`). |
| `ADMIN_PASSWORD_HASH` | Hash da senha (recomendado). Gere com `werkzeug.security.generate_password_hash`. |
| `ADMIN_PASSWORD` | Senha em texto puro (padrão `admin123`; só para testes). |
| `DATABASE_URL` | URI do banco (padrão: SQLite em `instance/quiz.db`). |
| `FLASK_DEBUG` | `1` ativa o modo debug (desligado por padrão). |

## Testes

```bash
pip install -r requirements-dev.txt
pytest -q
```

Os testes cobrem páginas públicas, correção e pontuação, autenticação do painel, cadastro e exclusão de conteúdo. A integração contínua roda no GitHub Actions (Python 3.10 e 3.12).

## Arquitetura

Aplicação monolítica em camadas, num único arquivo (`app.py`) com templates Jinja2.

```
quizeduca/
├── app.py              # modelos (SQLAlchemy), rotas e carga inicial de dados
├── templates/          # base, index, category, quiz, result e admin/
├── static/             # CSS e JS (barra de progresso)
├── tests/              # testes automatizados (pytest)
└── .github/workflows/  # CI
```

Modelo de domínio:

```mermaid
erDiagram
    CATEGORY ||--o{ QUIZ : contém
    QUIZ ||--o{ QUESTION : contém
    QUESTION ||--o{ OPTION : possui
    CATEGORY { int id string name string description }
    QUIZ { int id string title string description bool published }
    QUESTION { int id string text }
    OPTION { int id string text bool correct }
```

Excluir uma categoria ou quiz remove em cascata seus itens filhos.

## Limitações

- Sem cadastro de estudantes nem histórico de tentativas (de propósito: **nenhum dado de menores é coletado**)
- Sem edição de perguntas pelo painel (apenas criar/excluir)
- Sem proteção CSRF dedicada, recuperação de senha ou implantação em servidor
- Não publique em produção sem: `SECRET_KEY` própria, senha forte (hash), HTTPS, servidor WSGI (ex.: gunicorn) e revisão de segurança/privacidade (LGPD)

## Próximos passos

- [ ] Histórico de tentativas (com salvaguardas de privacidade)
- [ ] Edição de perguntas no painel
- [ ] Proteção CSRF (Flask-WTF)
- [ ] Níveis de dificuldade
- [ ] Deploy com gunicorn + HTTPS

## Autor

**Lucas Emanuel de Souza Santos** — Engenharia de Software, Universidade Veiga de Almeida (UVA), Rio de Janeiro/RJ.

## Licença

[MIT](LICENSE)
