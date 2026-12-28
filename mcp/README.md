# Connect an assistant to CodeAustral products

Use a client that supports remote MCP over Streamable HTTP. Add one URL from the table, choose the listed authentication method, and refresh the tool list. Start with the sample request to check the connection.

| Guide | Server URL | Sign in | First request |
| --- | --- | --- | --- |
| [FoodPhoto](https://foodphoto.ai/mcp/start) | `https://foodphoto.ai/mcp` | OAuth | Find three bakery styles and estimate one image. Stop before creating it. |
| [RoomRenovation](https://roomrenovation.ai/mcp/start) | `https://roomrenovation.ai/mcp/chatgpt` | None | Compare the floor area and amenities of Mercer Residences and Soho Courtyard Lofts. |
| [Wobistro](https://wobistro.com/mcp/start) | `https://wobistro.com/mcp/chatgpt` | None | Find two pizzeria layouts and estimate seating in 90 m² of dining space. |
| [AulasDeIA](https://aulasdeia.com/mcp/start) | `https://aulasdeia.com/mcp` | None | Busque cursos de automação para iniciantes e compare as ementas. |
| [CallTurbo](https://callturbo.com/phone-tools/connect) | `https://callturbo.com/phone-tools/mcp` | None | Compare shift coverage with appointment waitlist calls and show an example script for each. |
| [CallTurbo Scripts](https://callturbo.com/phone-tools/scripts) | `https://callturbo.com/phone-tools/scripts-mcp` | None | Draft a wedding guestbook greeting, then estimate how long it takes to read aloud. |

## AulasDeIA no ChatGPT

[Abra o AulasDeIA Course Finder no ChatGPT](https://chatgpt.com/plugins/plugin_asdk_app_6ac8fd4140388191b40b741e17b828c7) e selecione **Conectar**. Experimente perguntar “Quais cursos de IA para iniciantes ensinam automação? Compare duas ementas e inclua os links oficiais.” O plugin consulta o catálogo público. Aulas privadas e o progresso do aluno ficam fora da consulta.

## Choose a client

- **Cursor** users can merge the entries they want from [mcp.json](mcp.json) into their project’s `.cursor/mcp.json`.
- **VS Code** users can merge [vscode.json](vscode.json) into `.vscode/mcp.json`.
- **Codex** users can add individual sections from [config.toml](config.toml) to their MCP configuration.
- **Other remote clients** can use the URLs directly. In a client that supports custom connectors, use the server URL, not the guide URL. The path ending in `/chatgpt` is a public MCP endpoint. It does not indicate that a directory listing is available.

Review each entry before enabling it. Keep any existing servers in your configuration. Credentials belong in the product sign-in flow, never in the configuration file or the conversation.

## Work with account credits

For creative work in RoomRenovation or Wobistro, add a separate OAuth server at `https://roomrenovation.ai/mcp` or `https://wobistro.com/mcp/account`. FoodPhoto uses the account connection shown above. Each service checks its own account. Connecting servers does not pool balances.

1. Ask the assistant to read `get_usage` and show the available amount and reservations.
2. Request a `get_quote` estimate before generating images. Text and document work can be metered by actual use.
3. Confirm the exact output and quantity before generation. Check job status before retrying a request. Reuse a request ID only for the same operation.

The two public planning connections cannot change projects or charge an account. RoomRenovation covers four illustrative building models. Wobistro estimates are for planning and require professional review. AulasDeIA searches public course outlines only.

## Troubleshooting

A browser GET can return a help page or HTTP 405. Test through the client's MCP tool list. If it returns 401, sign in again on the correct product domain. If you see a rate limit, wait before retrying. For course or model details, use the exact identifier from the search results.
