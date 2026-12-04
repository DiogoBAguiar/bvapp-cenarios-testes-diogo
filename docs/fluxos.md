# Fluxos dos cenários

Especificação completa de cada cenário: objetivo, requisitos, ator, dados de teste, passos com o resultado esperado, fluxos alternativos, regras e diagrama. As dúvidas em aberto ficam em [pendências](pendencias.md).

[Voltar ao README](../README.md) · [Pendências](pendencias.md) · [Rastreabilidade](matriz-rastreabilidade.md)

| Cenário | Fluxo em Markdown | Teste funcional automatizado |
| --- | --- | --- |
| UCS001 | [Manter inversores](fluxos/UCS001_manter_inversores.md) | [.py](../functional_tests/ativos/inversores/test_UCS001_manter_inversores.py) |
| UCS003 | [Manter inversor com validação de unicidade e histórico](fluxos/UCS003_crud_variacao.md) | [.py](../functional_tests/ativos/inversores/test_UCS003_crud_variacao.py) |
| UCS005 | [Exportar consulta filtrada de inversores em todos os formatos](fluxos/UCS005_exportacao_1.md) | [.py](../functional_tests/ativos/inversores/test_UCS005_exportacao_1.py) |
| UCS006 | [Exportar ficha individual de inversores](fluxos/UCS006_exportacao_2.md) | [.py](../functional_tests/ativos/inversores/test_UCS006_exportacao_2.py) |
| UCS007 | [Tratar autorização e falha de exportação de inversores](fluxos/UCS007_exportacao_3.md) | [.py](../functional_tests/ativos/inversores/test_UCS007_exportacao_3.py) |
| UCS002 | [Manter marcas](fluxos/UCS002_manter_marcas.md) | [.py](../functional_tests/ativos/marcas/test_UCS002_manter_marcas.py) |
| UCS004 | [Manter fabricante com validação de contato e cancelamento](fluxos/UCS004_crud_variacao.md) | [.py](../functional_tests/ativos/marcas/test_UCS004_crud_variacao.py) |
| UCS008 | [Exportar consulta filtrada de fabricantes em todos os formatos](fluxos/UCS008_exportacao_1.md) | [.py](../functional_tests/ativos/marcas/test_UCS008_exportacao_1.py) |
| UCS009 | [Exportar ficha individual de fabricantes](fluxos/UCS009_exportacao_2.md) | [.py](../functional_tests/ativos/marcas/test_UCS009_exportacao_2.py) |
| UCS010 | [Tratar autorização e falha de exportação de fabricantes](fluxos/UCS010_exportacao_3.md) | [.py](../functional_tests/ativos/marcas/test_UCS010_exportacao_3.py) |
| UCS011 | [Recusar edição e exclusão por acesso direto sem permissão](fluxos/UCS011_acesso_direto_sem_permissao.md) | [.py](../functional_tests/ativos/test_UCS011_acesso_direto_sem_permissao.py) |
