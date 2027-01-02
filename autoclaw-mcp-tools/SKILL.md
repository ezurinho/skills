---
name: autoclaw-mcp-tools
description: Use when users ask to access configured MCP services, external data providers, stocks, funds, macro data, news, files, databases, or mention mcporter/MCP tools.
---

# AutoClaw MCP Tools

当前工作区已配置 MCP 服务。优先通过 `mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call` 调用这些服务；不要退回网页搜索，除非对应 MCP 服务不可用或用户明确要求网页搜索。

## 使用规则

- 先根据用户意图选择最匹配的 server.tool。
- 调用格式：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call <server>.<tool> key=value`。
- 对只有 `query` 参数的工具，使用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call <server>.<tool> query="..."`。
- 汇总答案时说明数据来自对应 MCP 服务。

## 可用工具

### autoclaw-productivity

- `autoclaw-productivity.productivity_list_connections`: List current Gmail, Google Calendar, Google Workspace, Microsoft 365, and Notion connection status inside AutoClaw.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.productivity_list_connections query="..."`
- `autoclaw-productivity.gmail_list_emails`: List recent Gmail messages for the connected Gmail connector.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.gmail_list_emails query="..."`
- `autoclaw-productivity.gmail_get_email`: Get a Gmail message with metadata and optional plain-text body preview.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.gmail_get_email query="..."`
- `autoclaw-productivity.gmail_create_draft`: Create a Gmail draft. Requires explicit confirmation.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.gmail_create_draft query="..."`
- `autoclaw-productivity.gmail_send_draft`: Send an existing Gmail draft. Requires explicit confirmation.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.gmail_send_draft query="..."`
- `autoclaw-productivity.google_calendar_list_events`: List Google Calendar events from the primary calendar.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.google_calendar_list_events query="..."`
- `autoclaw-productivity.google_calendar_query_freebusy`: Query Google Calendar busy slots for one or more calendars.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.google_calendar_query_freebusy query="..."`
- `autoclaw-productivity.google_calendar_create_event`: Create a Google Calendar event. Requires explicit confirmation.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.google_calendar_create_event query="..."`
- `autoclaw-productivity.google_drive_search_files`: Search Google Drive files available to the connected account.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.google_drive_search_files query="..."`
- `autoclaw-productivity.google_drive_get_file`: Get Google Drive file metadata and text preview when supported.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.google_drive_get_file query="..."`
- `autoclaw-productivity.google_workspace_search_files`: Search Google Workspace files available to the connected Google Workspace account.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.google_workspace_search_files query="..."`
- `autoclaw-productivity.google_workspace_get_file`: Get Google Workspace file metadata and text preview when supported.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.google_workspace_get_file query="..."`
- `autoclaw-productivity.google_workspace_create_doc`: Create a Google Doc and optionally write initial text. Requires explicit confirmation.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.google_workspace_create_doc query="..."`
- `autoclaw-productivity.google_workspace_get_doc`: Get a Google Doc and return a plain-text preview of its contents.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.google_workspace_get_doc query="..."`
- `autoclaw-productivity.google_workspace_update_doc`: Append text or replace matching text in a Google Doc. Requires explicit confirmation.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.google_workspace_update_doc query="..."`
- `autoclaw-productivity.google_workspace_create_sheet`: Create a Google Sheet and optionally write initial rows. Requires explicit confirmation.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.google_workspace_create_sheet query="..."`
- `autoclaw-productivity.google_workspace_get_sheet`: Get Google Sheet metadata or read a specific range.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.google_workspace_get_sheet query="..."`
- `autoclaw-productivity.google_workspace_update_sheet_range`: Write values into a Google Sheet range. Requires explicit confirmation.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.google_workspace_update_sheet_range query="..."`
- `autoclaw-productivity.google_workspace_append_sheet_rows`: Append rows to a Google Sheet. Requires explicit confirmation.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.google_workspace_append_sheet_rows query="..."`
- `autoclaw-productivity.google_workspace_create_presentation`: Create a Google Slides presentation and optionally add simple title/body slides. Requires explicit confirmation.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.google_workspace_create_presentation query="..."`
- `autoclaw-productivity.google_workspace_get_presentation`: Get Google Slides presentation metadata and slide text previews.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.google_workspace_get_presentation query="..."`
- `autoclaw-productivity.microsoft365_list_emails`: List recent Outlook emails for the connected Microsoft 365 account.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.microsoft365_list_emails query="..."`
- `autoclaw-productivity.microsoft365_get_email`: Get an Outlook email including plain-text body preview.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.microsoft365_get_email query="..."`
- `autoclaw-productivity.microsoft365_create_draft`: Create an Outlook draft message. Requires explicit confirmation.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.microsoft365_create_draft query="..."`
- `autoclaw-productivity.microsoft365_send_draft`: Send an Outlook draft by message id. Requires explicit confirmation.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.microsoft365_send_draft query="..."`
- `autoclaw-productivity.microsoft365_list_calendar_events`: List Outlook Calendar events for the connected Microsoft 365 account.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.microsoft365_list_calendar_events query="..."`
- `autoclaw-productivity.microsoft365_query_freebusy`: Query Microsoft 365 calendar busy slots for one or more schedules.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.microsoft365_query_freebusy query="..."`
- `autoclaw-productivity.microsoft365_create_calendar_event`: Create an Outlook Calendar event. Requires explicit confirmation.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.microsoft365_create_calendar_event query="..."`
- `autoclaw-productivity.microsoft365_search_files`: Search OneDrive or a SharePoint site drive for files.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.microsoft365_search_files query="..."`
- `autoclaw-productivity.microsoft365_get_file`: Get OneDrive or SharePoint file metadata and text preview when supported.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.microsoft365_get_file query="..."`
- `autoclaw-productivity.microsoft365_search_sharepoint_sites`: Search SharePoint sites to discover a site id before browsing its drive.
  - 调用：`mcporter --config C:\Users\<user>\.openclaw-autoclaw\workspace\config\mcporter.json call autoclaw-productivity.microsoft365_search_sharepoint_sites query="..."`
