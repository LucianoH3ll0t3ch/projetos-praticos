def dados(nome: str, cpf: str, dtnascimento: str) -> None:
    """Captura e exibe dados básicos do usuário.

    Args:
        nome: Nome completo
        cpf: CPF (apenas números)
        dtnascimento: Data de nascimento (DD/MM/AAAA)
    """
    print(f"Nome: {nome}")
    print(f"CPF: {cpf}")
    print(f"Data de nascimento: {dtnascimento}")


if __name__ == "__main__":
    try:
        nome = input("Escreva seu nome: ").strip()
        cpf = input("Escreva seu CPF (apenas números): ").strip()
        dtnascimento = input("Sua data de nascimento (DD/MM/AAAA): ").strip()

        if not nome or not cpf or not dtnascimento:
            print("Erro: Todos os campos são obrigatórios")
        else:
            dados(nome=nome, cpf=cpf, dtnascimento=dtnascimento)
    except KeyboardInterrupt:
        print("\nCancelado pelo usuário")
    except Exception as e:
        print(f"Erro: {e}")
