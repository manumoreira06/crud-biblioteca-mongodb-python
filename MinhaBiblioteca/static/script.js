
const botaoAdicionar = document.getElementById("btn-adicionar");
const formularioLivro = document.getElementById("formulario-livro");
const botaoFechar = document.getElementById("fechar-formulario");
const formulario = document.getElementById("form-livro");
const listaLivros = document.querySelector(".lista-livros");
let todosLivros = [];
let filtroAtual = "todos";

// Guarda o ID do livro que está sendo editado.
// Se for null, significa que estamos cadastrando um livro novo.
let livroEditando = null;


// ABRIR E FECHAR O FORMULÁRIO

botaoAdicionar.addEventListener("click", function() {

    livroEditando = null;
    formulario.reset();

    formularioLivro.hidden = false;
});

botaoFechar.addEventListener("click", function() {

    formularioLivro.hidden = true;
    formulario.reset();
    livroEditando = null;

});


// CRIAR UM CARD PARA CADA LIVRO

function criarCardLivro(livro) {
    

    const card = document.createElement("div");
    card.classList.add("livro");

    const capa = document.createElement("div");
    capa.classList.add("capa-livro");
    
    const imagemCapa = document.createElement("img");

    if (livro.capa) {
        imagemCapa.src = livro.capa;
        imagemCapa.alt = "Capa de " + livro.nomelivro;
        capa.appendChild(imagemCapa);
    }

    const informacoes = document.createElement("div");
    informacoes.classList.add("info-livro");

    const titulo = document.createElement("h3");
    titulo.textContent = livro.nomelivro;

    const autor = document.createElement("p");
    autor.textContent = livro.autor;

    const genero = document.createElement("p");
    genero.textContent = livro.genero;

    const categoria = document.createElement("span");
    categoria.classList.add("categoria");
    categoria.textContent = livro.cat;

    const acoes = document.createElement("div");
    acoes.classList.add("acoes-livro");

    // BOTÃO EDITAR

    const botaoEditar = document.createElement("button");
    botaoEditar.textContent = "Editar";
    botaoEditar.classList.add("btn-editar");

    botaoEditar.addEventListener("click", function() {

        livroEditando = livro._id;

        document.getElementById("nome").value = livro.nomelivro;
        document.getElementById("autor").value = livro.autor;
        document.getElementById("genero").value = livro.genero;
        document.getElementById("categoria").value = livro.cat;

        formularioLivro.hidden = false;

    });

    // BOTÃO EXCLUIR

    const botaoExcluir = document.createElement("button");
    botaoExcluir.textContent = "Excluir";
    botaoExcluir.classList.add("btn-excluir");

    botaoExcluir.addEventListener("click", async function() {

        const confirmar = confirm(
            `Deseja realmente excluir o livro "${livro.nomelivro}"?`
        );

        if (!confirmar) {
            return;
        }

        try {

            const resposta = await fetch("/excluir-livro", {

                method: "DELETE",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    id: livro._id
                })

            });

            const resultado = await resposta.json();

            if (!resposta.ok) {
                throw new Error(resultado.erro);
            }

            alert(resultado.mensagem);

            await carregarLivros();

        } catch (erro) {

            console.error(erro);
            alert("Não foi possível excluir o livro.");

        }

    });

    informacoes.appendChild(titulo);
    informacoes.appendChild(autor);
    informacoes.appendChild(genero);
    informacoes.appendChild(categoria);

    acoes.appendChild(botaoEditar);
    acoes.appendChild(botaoExcluir);

    informacoes.appendChild(acoes);

    card.appendChild(capa);
    card.appendChild(informacoes);

    listaLivros.appendChild(card);
}



// FILTRAR OS LIVROS

function filtrarLivros() {

    let livrosFiltrados = todosLivros;

    if (filtroAtual !== "todos") {

        livrosFiltrados = todosLivros.filter(function(livro) {
            return livro.cat === filtroAtual;
        });

    }

    listaLivros.innerHTML = "";

    livrosFiltrados.forEach(function(livro) {
        criarCardLivro(livro);
    });

}


// ATUALIZAR OS CONTADORES

function atualizarResumo(livros) {

    document.getElementById("total-livros").textContent = livros.length;

    document.getElementById("livros-lidos").textContent =
        livros.filter(livro => livro.cat === "lido").length;

    document.getElementById("livros-lendo").textContent =
        livros.filter(livro => livro.cat === "lendo").length;

    document.getElementById("livros-desejo").textContent =
        livros.filter(livro => livro.cat === "desejo").length;
}


// BUSCAR OS LIVROS NO BANCO DE DADOS

// BUSCAR OS LIVROS NO BANCO DE DADOS

async function carregarLivros() {

    try {

        const resposta = await fetch("/listar-livros");

        if (!resposta.ok) {
            throw new Error("Erro ao buscar os livros.");
        }

        todosLivros = await resposta.json();

        filtrarLivros();

        atualizarResumo(todosLivros);

    } catch (erro) {

        console.error(erro);
        alert("Não foi possível carregar os livros.");

    }

}

// NAVEGAÇÃO DO MENU LATERAL

const linksMenu = document.querySelectorAll(".sidebar nav a");

linksMenu.forEach(function(link) {

    link.addEventListener("click", function(event) {

        event.preventDefault();

        filtroAtual = link.dataset.filtro;

        linksMenu.forEach(function(item) {
            item.classList.remove("ativo");
        });

        link.classList.add("ativo");

        filtrarLivros();

    });

});


// CADASTRAR OU EDITAR UM LIVRO

formulario.addEventListener("submit", async function(event) {

    event.preventDefault();

    const livro = {

        nomelivro: document.getElementById("nome").value,
        autor: document.getElementById("autor").value,
        genero: document.getElementById("genero").value,
        cat: document.getElementById("categoria").value

    };

    // Decide qual rota e método serão utilizados.

    const editando = livroEditando !== null;

    const rota = editando ? "/editar-livro" : "/adicionar-livro";
    const metodo = editando ? "PUT" : "POST";

    // Se estiver editando, inclui o ID do livro.

    if (editando) {
        livro.id = livroEditando;
    }

    try {

        const resposta = await fetch(rota, {

            method: metodo,

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(livro)

        });

        const resultado = await resposta.json();

        if (!resposta.ok) {
            throw new Error(resultado.erro || "Erro ao salvar o livro.");
        }

        formulario.reset();
        formularioLivro.hidden = true;

        livroEditando = null;

        await carregarLivros();

        alert(resultado.mensagem);

    } catch (erro) {

        console.error(erro);
        alert("Não foi possível salvar o livro.");

    }

});


// CARREGAR OS LIVROS QUANDO A PÁGINA ABRIR

carregarLivros();
