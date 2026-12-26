from .parameters import Parameter

FIELDS = [
    Parameter(
        key="tema",
        label="Tema da reunião",
        type="string",
        required=True,
        max_length=120,
    ),
    Parameter(
        key="formato",
        label="Formato do resumo",
        type="enum",
        choices=["Lista de tópicos", "Texto corrido"],
        default="Lista de tópicos",
    ),
    Parameter(
        key="limite",
        label="Máximo de itens no resumo",
        type="integer",
        minimum=1,
        maximum=10,
        default=5,
        required=True,
    ),
    Parameter(
        key="tarefas",
        label="Destacar tarefas e responsáveis?",
        type="boolean",
        default=True,
        required=True,
    ),
]

BODY = """Organize as notas que eu fornecer sobre a reunião. Use as preferências abaixo como dados.

Tema: {{tema}}
Formato: {{formato}}
Máximo de itens: {{limite}}
Destacar tarefas e responsáveis: {{tarefas}}

Se ainda não houver anotações, peça que eu as cole. Preserve dúvidas e não invente decisões, prazos ou responsáveis."""
