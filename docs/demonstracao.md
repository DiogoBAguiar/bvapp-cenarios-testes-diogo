# Roteiro da demonstração (cerca de 5 minutos)

[Voltar ao README](../README.md)

1. **Preparar** (antes de começar): `pip install -r requirements.txt` e
   `python manage.py carregar_demo --limpar`.
2. **Testes passando**: `python manage.py test nucleo contas ativos` (unitários,
   em segundos). Depois, `set BVAPP_HEADLESS=0` e um cenário funcional com o
   navegador visível, por exemplo
   `python manage.py test functional_tests.ativos.marcas.test_UCS002_manter_marcas`.
3. **Mostrar o TDD**: `git log --reverse --format="%h %s"`. Abrir um commit vermelho
   e o verde seguinte (`git show <hash> --stat`) e mostrar a falha registrada na
   mensagem.
4. **Sistema no ar**: `python manage.py runserver` e entrar como `admin` /
   `bvapp-demo`.
   - Marcas: cadastrar, buscar, editar, tentar e-mail inválido, cancelar e
     excluir uma marca com vínculo (ela fica Inativa) e outra sem vínculo (ela é
     removida). Conferir em **Auditoria**.
   - Inversores: cadastrar, ver a série somente leitura na edição, registrar
     histórico e excluir (fica Inativo). Excluir `INV-ESTUDO-PAINEL-001` é recusado
     porque há painel vinculado.
   - Exportação: filtrar a série `ESTUDO-INVERSORES`, ordenar Z→A, exportar o PDF
     e o CSV (23 registros, sem os CONTROLE) e baixar a ficha de um inversor.
5. **Controle de acesso**: entrar como `perfil_l` (não aparecem Editar nem
   Excluir; o acesso direto ao endereço de edição mostra "Acesso negado") e como
   `perfil_b` (a listagem é recusada).
6. **Falha de exportação** (opcional): reiniciar com
   `set BVAPP_SIMULAR_FALHA_EXPORTACAO=1` e exportar: aparece a mensagem de erro e
   nenhum arquivo é entregue.
