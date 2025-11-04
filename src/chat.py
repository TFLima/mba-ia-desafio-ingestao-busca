from search import search_prompt, search_and_answer

def main():
    chain = search_prompt()

    if not chain:
        print("Não foi possível iniciar o chat. Verifique os erros de inicialização.")
        return
    
    print("Chat inicializado. Digite sua pergunta (ou 'sair' para encerrar):")

    while True:
        try:
            user_input = input("Você: ").strip()
        except EOFError:
            break

        if not user_input or user_input.lower() in {"sair", "exit", "quit"}:
            break

        # Buscar contexto e gerar resposta
        resposta = search_and_answer(user_input, chain)
        print(f"Assistente: {resposta}\n")

if __name__ == "__main__":
    main()