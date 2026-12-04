/*
 * Exportação em andamento (UCS007/UCS010 [RN3]).
 * Autor: Diogo Bruno Ferreira Martins de Aguiar
 *
 * Ao acionar um link ".exportar", a tela indica o andamento e ignora novos
 * cliques até o servidor devolver o cookie com o mesmo token do pedido.
 */
(function () {
  "use strict";
  var COOKIE = "bvapp_exportacao";
  var LIMITE_MS = 60000;

  function lerCookie(nome) {
    var item = document.cookie.split("; ").find(function (c) { return c.indexOf(nome + "=") === 0; });
    return item ? item.split("=")[1] : null;
  }

  function avisar(texto) {
    var status = document.getElementById("status-exportacao");
    if (status) { status.textContent = texto; }
  }

  function concluir(link, rotulo, texto) {
    link.textContent = rotulo;
    link.removeAttribute("aria-disabled");
    delete link.dataset.andamento;
    avisar(texto);
  }

  function exportar(evento) {
    var link = evento.currentTarget;
    evento.preventDefault();
    if (link.dataset.andamento) { return; }  // impede novo acionamento
    var rotulo = link.textContent;
    var token = String(Date.now());
    var url = new URL(link.href);
    url.searchParams.set("token", token);

    link.dataset.andamento = "1";
    link.setAttribute("aria-disabled", "true");
    link.textContent = "Exportação em andamento…";
    avisar("");

    var inicio = Date.now();
    var espera = setInterval(function () {
      if (lerCookie(COOKIE) === token) {
        clearInterval(espera);
        document.cookie = COOKIE + "=; Max-Age=0; path=/";
        concluir(link, rotulo, "Arquivo obtido com sucesso.");
      } else if (Date.now() - inicio > LIMITE_MS) {
        clearInterval(espera);
        concluir(link, rotulo, "Não foi possível confirmar a obtenção do arquivo.");
      }
    }, 250);
    window.location.href = url.toString();
  }

  document.querySelectorAll("a.exportar").forEach(function (link) {
    link.addEventListener("click", exportar);
  });
})();
