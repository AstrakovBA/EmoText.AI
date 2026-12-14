from app.llm.gigachat import GigaChatProvider


def main():

    giga = GigaChatProvider()

    response = giga.generate(
        "Объясни в двух предложениях, что такое BPMN."
    )

    print(response)


if __name__ == "__main__":
    main()