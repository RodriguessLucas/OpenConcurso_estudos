# Dependências locais do Markdown

- Marked 18.4.1, obtido do pacote oficial `marked` no registro npm. [Código](https://github.com/markedjs/marked), licença em `marked-LICENSE.txt`.
- DOMPurify 3.5.1, obtido do pacote oficial `dompurify` no registro npm. [Código](https://github.com/cure53/DOMPurify), licenças em `dompurify-LICENSE.txt` e `dompurify-LICENSE-MPL.txt`.

Os arquivos são distribuídos localmente para funcionar offline; não há carregamento por CDN. `sistema/markdown.js` limita elementos, atributos e protocolos de links após a conversão. Imagens e HTML ativo não são renderizados. Não edite os arquivos distribuídos; atualize a versão e execute os testes ao substituí-los.

- `marked.umd.js`: SHA-256 `37cbf86d5a315ddec5bfdbe48e4faa381d58f15bd1fc8d2b304d7dd72adff6bb`.
- `purify.min.js`: SHA-256 `a13be6d8a4a810f42894a3112b219d642e403146100afee22d923a0ae9476d64`.
