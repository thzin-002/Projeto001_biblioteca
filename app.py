import csv
from tkinter import messagebox, filedialog
import customtkinter as ctk
import mysql.connector
import repositorio

livros_atuais = []


def renderizar_lista(livros):
    global livros_atuais
    livros_atuais = livros

    for item in frame_lista.winfo_children():
        item.destroy()

    if not livros:
        ctk.CTkLabel(
            frame_lista,
            text="Nenhum livro cadastrado.",
            font=("Arial", 16)
        ).pack(pady=30)
        return

    for livro in livros:
        criar_card_livro(livro)


def atualizar_lista():
    try:
        livros = repositorio.listar_livros()
        renderizar_lista(livros)
    except mysql.connector.Error as erro:
        messagebox.showerror(
            "Erro de Banco de Dados",
            f"Não foi possível carregar os livros:\n{erro}"
        )


def pesquisar_livro(event=None):
    termo = entry_busca.get().strip()
    try:
        livros = repositorio.buscar_livros(termo)
        renderizar_lista(livros)
    except mysql.connector.Error as erro:
        messagebox.showerror(
            "Erro na Busca",
            f"Não foi possível pesquisar os livros:\n{erro}"
        )


def limpar_busca(event=None):
    entry_busca.delete(0, "end")
    atualizar_lista()


def cadastrar_livro(event=None):
    isbn = entry_isbn.get().strip()
    titulo = entry_titulo.get().strip()
    genero = entry_genero.get().strip()
    editora = entry_editora.get().strip()
    ano_texto = entry_ano.get().strip()

    if not isbn or not titulo or not genero or not editora or not ano_texto:
        messagebox.showwarning(
            "Aviso",
            "Preencha todos os campos do livro!"
        )
        return

    try:
        ano = int(ano_texto)
    except ValueError:
        messagebox.showwarning(
            "Aviso",
            "Digite um ano de publicação válido!"
        )
        return

    if ano <= 0:
        messagebox.showwarning(
            "Aviso",
            "O ano de publicação deve ser maior que zero!"
        )
        return

    try:
        repositorio.inserir_livro(isbn, titulo, genero, editora, ano)
        limpar_campos()
        atualizar_lista()
        messagebox.showinfo(
            "Sucesso",
            "Livro salvo com sucesso!"
        )
    except mysql.connector.Error as erro:
        messagebox.showerror(
            "Erro ao Salvar",
            f"Não foi possível cadastrar o livro:\n{erro}"
        )


def limpar_campos():
    entry_isbn.delete(0, "end")
    entry_titulo.delete(0, "end")
    entry_genero.delete(0, "end")
    entry_editora.delete(0, "end")
    entry_ano.delete(0, "end")


def criar_card_livro(livro):
    codigo_geral = livro[0]
    isbn = livro[1]
    titulo = livro[2]
    genero = livro[3]
    editora = livro[4]
    ano = livro[5]

    frame_livro = ctk.CTkFrame(
        frame_lista,
        fg_color=("#e6e6e6", "#252525"),
        corner_radius=8,
        height=72
    )
    frame_livro.pack(fill="x", padx=10, pady=6)
    frame_livro.pack_propagate(False)

    texto = f"[{codigo_geral}] {titulo} | ISBN: {isbn}\nGênero: {genero} | Editora: {editora} | Ano: {ano}"

    label_livro = ctk.CTkLabel(
        frame_livro,
        text=texto,
        font=("Arial", 14, "bold"),
        anchor="w",
        justify="left"
    )
    label_livro.pack(side="left", padx=15, fill="x", expand=True)

    btn_excluir = ctk.CTkButton(
        frame_livro,
        text="Excluir",
        width=85,
        height=35,
        fg_color="#ff1f3d",
        hover_color="#d9142e",
        font=("Arial", 13, "bold"),
        command=lambda c=codigo_geral, t=titulo: excluir_item(c, t)
    )
    btn_excluir.pack(side="right", padx=10)


def excluir_item(codigo_geral, titulo):
    resposta = messagebox.askyesno(
        "Excluir livro",
        f"Deseja excluir o livro '{titulo}' (Código {codigo_geral})?"
    )

    if not resposta:
        return

    try:
        repositorio.excluir_livro(codigo_geral)
        atualizar_lista()
    except mysql.connector.Error as erro:
        messagebox.showerror(
            "Erro ao Excluir",
            f"Não foi possível excluir o livro:\n{erro}"
        )


def exportar_csv():
    if not livros_atuais:
        messagebox.showwarning("Aviso", "Não há livros na listagem para exportar!")
        return

    caminho = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("Arquivo CSV", "*.csv")],
        initialfile="acervo_biblioteca.csv",
        title="Exportar Relatório do Acervo"
    )

    if not caminho:
        return

    with open(caminho, mode="w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.writer(arquivo, delimiter=";")
        escritor.writerow(["Código Geral", "ISBN", "Título", "Gênero", "Editora", "Ano de Publicação"])
        for livro in livros_atuais:
            escritor.writerow(livro)

    messagebox.showinfo("Sucesso", "Relatório CSV exportado com sucesso!")


def alternar_tema():
    if switch_tema.get() == 1:
        ctk.set_appearance_mode("dark")
        switch_tema.configure(text="Modo Escuro")
    else:
        ctk.set_appearance_mode("light")
        switch_tema.configure(text="Modo Claro")


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

janela = ctk.CTk()
janela.title("Biblioteca Ennius Muniz - Senac-DF")
janela.geometry("760x790")
janela.resizable(False, False)
janela.configure(fg_color=("#f2f2f2", "#111111"))

janela.bind("<Control-s>", cadastrar_livro)
janela.bind("<Escape>", limpar_busca)

frame_topo = ctk.CTkFrame(janela, fg_color="transparent")
frame_topo.pack(fill="x", padx=70, pady=(20, 12))

titulo = ctk.CTkLabel(
    frame_topo,
    text="=== GESTÃO DE ACERVO DA BIBLIOTECA ===",
    font=("Arial", 21, "bold")
)
titulo.pack(side="left")

switch_tema = ctk.CTkSwitch(
    frame_topo,
    text="Modo Escuro",
    font=("Arial", 12, "bold"),
    command=alternar_tema
)
switch_tema.select()
switch_tema.pack(side="right")

entry_isbn = ctk.CTkEntry(
    janela,
    placeholder_text="1. ISBN (Ex: 978-8535914849)",
    width=620,
    height=38,
    font=("Arial", 14)
)
entry_isbn.pack(pady=5)

entry_titulo = ctk.CTkEntry(
    janela,
    placeholder_text="2. Título do Livro (Ex: Dom Casmurro)",
    width=620,
    height=38,
    font=("Arial", 14)
)
entry_titulo.pack(pady=5)

entry_genero = ctk.CTkEntry(
    janela,
    placeholder_text="3. Gênero (Ex: Romance)",
    width=620,
    height=38,
    font=("Arial", 14)
)
entry_genero.pack(pady=5)

entry_editora = ctk.CTkEntry(
    janela,
    placeholder_text="4. Editora (Ex: Companhia das Letras)",
    width=620,
    height=38,
    font=("Arial", 14)
)
entry_editora.pack(pady=5)

entry_ano = ctk.CTkEntry(
    janela,
    placeholder_text="5. Ano de Publicação (Ex: 2024)",
    width=620,
    height=38,
    font=("Arial", 14)
)
entry_ano.pack(pady=5)

frame_acoes = ctk.CTkFrame(janela, fg_color="transparent")
frame_acoes.pack(pady=12)

btn_salvar = ctk.CTkButton(
    frame_acoes,
    text="Salvar Livro",
    width=220,
    height=42,
    fg_color="#00e676",
    hover_color="#00b85c",
    text_color="black",
    font=("Arial", 15, "bold"),
    command=cadastrar_livro
)
btn_salvar.pack(side="left", padx=8)

btn_exportar = ctk.CTkButton(
    frame_acoes,
    text="Exportar Relatório (.CSV)",
    width=220,
    height=42,
    fg_color="#2979ff",
    hover_color="#1565c0",
    font=("Arial", 14, "bold"),
    command=exportar_csv
)
btn_exportar.pack(side="left", padx=8)

frame_busca = ctk.CTkFrame(janela, fg_color="transparent")
frame_busca.pack(pady=(4, 8))

entry_busca = ctk.CTkEntry(
    frame_busca,
    placeholder_text="Pesquisar livro por título...",
    width=410,
    height=38,
    font=("Arial", 14)
)
entry_busca.pack(side="left", padx=(0, 8))
entry_busca.bind("<Return>", pesquisar_livro)

btn_pesquisar = ctk.CTkButton(
    frame_busca,
    text="Pesquisar",
    width=105,
    height=38,
    font=("Arial", 13, "bold"),
    command=pesquisar_livro
)
btn_pesquisar.pack(side="left", padx=(0, 6))

btn_limpar = ctk.CTkButton(
    frame_busca,
    text="Limpar",
    width=90,
    height=38,
    fg_color="#555555",
    hover_color="#3d3d3d",
    font=("Arial", 13, "bold"),
    command=limpar_busca
)
btn_limpar.pack(side="left")

label_salvos = ctk.CTkLabel(
    janela,
    text="Livros Cadastrados:",
    font=("Arial", 19, "bold")
)
label_salvos.pack(anchor="w", padx=70, pady=(4, 6))

frame_lista = ctk.CTkScrollableFrame(
    janela,
    width=620,
    height=260,
    fg_color=("#ffffff", "#181818"),
    corner_radius=10
)
frame_lista.pack(pady=(0, 15))

atualizar_lista()
janela.mainloop()