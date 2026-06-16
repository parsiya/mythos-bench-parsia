# GitHub Copilot SDK For Go
Date: 2026-04-25
Updated: 2026-06-11
Source: https://github.com/github/copilot-sdk/blob/main/docs/getting-started.md
Source: tmp/copilot-sdk/go/README.md
Source: tmp/copilot-sdk/docs/auth/index.md
Source: tmp/copilot-sdk/docs/features/mcp.md
Source: tmp/copilot-sdk/go/rpc/zsession_events.go

## Purpose
This note is generic reference material for using the GitHub Copilot SDK from Go. It is meant for future AI sessions that need to build or modify a Go app that talks to Copilot programmatically.

## Install

```sh
go get github.com/github/copilot-sdk/go
```

The local app should use Go 1.24 or newer with current SDK releases.

## Mental Model

* The SDK provides a Go client for a Copilot CLI runtime.
* A `Client` owns the runtime connection.
* A `Session` owns one conversation with selected model, tool surface, system message, and event stream.
* The common one-shot flow is: create client, start client, create session, send prompt, wait for final assistant response, disconnect session, stop client.
* The SDK can spawn and manage the Copilot CLI runtime, or connect to an existing headless runtime.

## Minimal One-Shot Example

```go
package main

import (
  "context"
  "fmt"
  "log"

  copilot "github.com/github/copilot-sdk/go"
)

func main() {
  ctx := context.Background()

  client := copilot.NewClient(&copilot.ClientOptions{
    LogLevel: "error",
  })
  if err := client.Start(ctx); err != nil {
    log.Fatal(err)
  }
  defer func() { _ = client.Stop() }()

  session, err := client.CreateSession(ctx, &copilot.SessionConfig{
    Model: "gpt-5",
  })
  if err != nil {
    log.Fatal(err)
  }
  defer func() { _ = session.Disconnect() }()

  reply, err := session.SendAndWait(ctx, copilot.MessageOptions{
    Prompt: "What is 2 + 2?",
  })
  if err != nil {
    log.Fatal(err)
  }

  if reply != nil {
    if data, ok := reply.Data.(*copilot.AssistantMessageData); ok {
      fmt.Println(data.Content)
    }
  }
}
```

## Client Options

* `copilot.NewClient(options)` creates a client. Pass `nil` for defaults or a `ClientOptions` struct for explicit runtime settings.
* `ClientOptions.Connection` controls how the app connects to the Copilot runtime.
* `copilot.StdioConnection{Path, Args}` spawns a runtime over stdio. This is the default when no connection is set.
* `copilot.TCPConnection{Port, ConnectionToken, Path, Args}` spawns a runtime that listens on TCP.
* `copilot.URIConnection{URL, ConnectionToken}` connects to an existing runtime and does not spawn a process.
* `ClientOptions.WorkingDirectory` sets the runtime process working directory.
* `ClientOptions.BaseDirectory` sets `COPILOT_HOME` for spawned runtimes and controls Copilot data/session state location.
* `ClientOptions.LogLevel` accepts values such as `error`, `warning`, `info`, and `debug`.
* `ClientOptions.GitHubToken` provides explicit auth and takes priority over logged-in user auth.
* `ClientOptions.UseLoggedInUser` controls whether stored auth can be used. Default is true unless `GitHubToken` is provided.
* `ClientOptions.Telemetry` enables OpenTelemetry export when set.
* `ClientOptions.Mode` changes default tool surface and safety defaults. `ModeCopilotCli` is the default. `ModeEmpty` opts into safer empty defaults and requires explicit storage or an external runtime.

## Auth

* By default, the runtime can use stored Copilot CLI credentials or GitHub CLI auth for the logged-in user.
* Use `GitHubToken` only when the app needs explicit token-based auth.
* `GitHubToken` and `UseLoggedInUser` cannot be used with `URIConnection`, because an external runtime manages its own auth.
* `COPILOT_CLI_PATH` can point the SDK at a specific Copilot CLI executable.

## Session Config

* `Model` selects the model, for example `gpt-5`, `gpt-4.1`, or `claude-sonnet-4.5`.
* `ReasoningEffort` selects effort for models that support it. Known values include `low`, `medium`, `high`, and `xhigh`.
* `Streaming: copilot.Bool(true)` enables streaming delta events.
* `SystemMessage` customizes the system prompt. Use mode `append`, `replace`, or `customize`.
* `Tools` exposes caller-defined tools.
* `AvailableTools` is an allowlist. When set, only matching tools are available.
* `ExcludedTools` is a denylist. It is ignored if `AvailableTools` is set.
* `OnPermissionRequest` handles permission requests before tool execution.
* `OnUserInputRequest` enables the agent to request user input.
* `Provider` configures a custom provider for BYOK / custom API routing.
* `WorkingDirectory` sets the session working directory for tool operations.
* `EnableConfigDiscovery`, `EnableSkills`, `EnableSessionStore`, and related fields control discovery and storage behavior.

## Sending Messages

* `session.Send(ctx, copilot.MessageOptions{Prompt: prompt})` sends a message and returns a message ID.
* `session.SendAndWait(ctx, copilot.MessageOptions{Prompt: prompt})` sends a message and waits until `session.idle`.
* `SendAndWait` still delivers events to handlers registered with `session.On(...)` while waiting.
* `MessageOptions.Attachments` can attach files, directories, images, selections, blobs, or GitHub references depending on attachment type.
* `MessageOptions.RequestHeaders` can send custom per-turn HTTP headers for outbound model requests.
* `MessageOptions.DisplayPrompt` can show different prompt text in timeline displays.

## Receiving Events
Use `session.On(func(event copilot.SessionEvent) { ... })` to subscribe to events. The returned function unsubscribes the handler.

Common event payloads:

* `AssistantMessageData`: final assistant response text and metadata.
* `AssistantMessageDeltaData`: streaming response chunk when streaming is enabled.
* `AssistantReasoningData`: final reasoning content when model/runtime emits it.
* `AssistantReasoningDeltaData`: streaming reasoning chunk when available.
* `AssistantUsageData`: per-model-call usage and timing data.
* `SessionUsageInfoData`: current context-window token accounting.
* `SessionIdleData`: session is idle after work completes.
* `SessionErrorData`: session-level error.
* `ToolExecutionStartData`, `ToolExecutionCompleteData`, and related tool events: tool execution lifecycle.
* `PermissionRequestedData` and `PermissionCompletedData`: permission lifecycle when tools need approval.

## Assistant Message Data
`AssistantMessageData` useful fields include:

* `Content`: final assistant text.
* `MessageID`: assistant message identifier.
* `APICallID`: provider completion/response identifier when available.
* `InteractionID`: CAPI interaction ID when available.
* `RequestID`: provider request trace ID when available.
* `ServiceRequestID`: Copilot service request ID when available.
* `Model`: model that produced the response when known.
* `OutputTokens`: actual output token count from API response when available.

## Usage Data
`AssistantUsageData` useful fields include:

* `InputTokens`: input tokens consumed.
* `OutputTokens`: output tokens produced.
* `ReasoningTokens`: output tokens used for reasoning when available.
* `CacheReadTokens`: tokens read from prompt cache.
* `CacheWriteTokens`: tokens written to prompt cache.
* `Duration`: API call duration in milliseconds.
* `TimeToFirstTokenMs`: time to first token in milliseconds when available.
* `InterTokenLatencyMs`: average inter-token latency in milliseconds when available.
* `ProviderCallID`: provider request trace ID.
* `ServiceRequestID`: Copilot service request ID.
* `Model`: model identifier used for the call.
* `ReasoningEffort`: reasoning effort used for the call when available.

`SessionUsageInfoData` useful fields include:

* `CurrentTokens`: current total context-window token count.
* `ConversationTokens`: non-system conversation tokens.
* `SystemTokens`: system message tokens.
* `ToolDefinitionsTokens`: tool definition tokens.
* `MessagesLength`: number of messages in conversation.
* `TokenLimit`: model context-window token limit.

`SessionShutdownData` contains aggregate shutdown metrics such as `TotalAPIDurationMs`, `TotalPremiumRequests`, `TotalNanoAiu`, and per-model `ModelMetrics`. Do not request shutdown just to get stats unless the app deliberately wants shutdown lifecycle behavior.

## Tool Access And Permissions
The SDK can expose built-in tools, custom tools, MCP tools, slash commands, and user-input requests. Tool access should be explicit.

To disable all tools for a session:

```go
session, err := client.CreateSession(ctx, &copilot.SessionConfig{
  Model:          "gpt-5",
  AvailableTools: []string{},
})
```

To approve all tool permissions for a session with tools enabled:

```go
session, err := client.CreateSession(ctx, &copilot.SessionConfig{
  Model:               "gpt-5",
  OnPermissionRequest: copilot.PermissionHandler.ApproveAll,
})
```

Notes:

* `AvailableTools` set to an empty non-nil slice means no tools are allowed.
* `OnPermissionRequest` is only relevant when tools can request permissions.
* `copilot.PermissionHandler.ApproveAll` is equivalent in spirit to direct CLI full approval, but it is configured in Go rather than with CLI flags.
* For fine-grained control, implement a custom `PermissionHandlerFunc` and return a `rpc.PermissionDecision` variant.

## Custom Tools
Use `copilot.DefineTool` for typed tools with generated JSON schema.

```go
type LookupParams struct {
  ID string `json:"id" jsonschema:"Issue identifier"`
}

lookupIssue := copilot.DefineTool(
  "lookup_issue",
  "Fetch issue details",
  func(params LookupParams, inv copilot.ToolInvocation) (string, error) {
    return "issue " + params.ID, nil
  },
)

session, err := client.CreateSession(ctx, &copilot.SessionConfig{
  Model: "gpt-5",
  Tools: []copilot.Tool{lookupIssue},
})
```

Tool notes:

* A `Tool` can also be constructed manually for more control over schema and result shape.
* `OverridesBuiltInTool` must be true to intentionally replace a built-in tool name.
* `SkipPermission` allows a custom tool to run without permission prompts.

## Headless Runtime
Start an external runtime:

```sh
copilot --headless --port 4321
```

Connect from Go:

```go
client := copilot.NewClient(&copilot.ClientOptions{
  Connection: copilot.URIConnection{URL: "localhost:4321"},
})
```

When using `URIConnection`, the SDK does not spawn or manage the runtime process.

## Custom Providers
The SDK supports custom providers through `ProviderConfig`.

OpenAI-compatible example:

```go
session, err := client.CreateSession(ctx, &copilot.SessionConfig{
  Model: "gpt-4",
  Provider: &copilot.ProviderConfig{
    Type:    "openai",
    BaseURL: "https://api.example.com/v1",
    APIKey:  os.Getenv("CUSTOM_API_KEY"),
  },
})
```

Provider notes:

* `Model` is required when using a custom provider.
* Provider type can be `openai`, `azure`, or `anthropic`.
* Azure endpoints must use `Type: "azure"`.
* Azure `BaseURL` should be the host, not a full `/openai/v1` path.

## Telemetry
Providing `ClientOptions.Telemetry` enables OpenTelemetry export.

```go
client := copilot.NewClient(&copilot.ClientOptions{
  Telemetry: &copilot.TelemetryConfig{
    ExporterType: "file",
    FilePath:     "./traces.jsonl",
    SourceName:   "my-app",
  },
})
```

Useful fields:

* `OTLPEndpoint`: OTLP HTTP endpoint.
* `FilePath`: JSONL trace output path.
* `ExporterType`: `otlp-http` or `file`.
* `SourceName`: instrumentation scope name.
* `CaptureContent`: whether to capture message content.

## Lifecycle Notes

* Prefer `SendAndWait` for simple request/response flows.
* Use `Send` plus event handlers when the app needs custom waiting or streaming behavior.
* Use `Abort(ctx)` to cancel in-flight work while keeping the session usable.
* Use `Disconnect()` for normal session cleanup. It releases in-memory resources and preserves disk state.
* Use session shutdown RPC only when the app intentionally wants shutdown lifecycle behavior.
* Always stop the client when finished, unless using an externally managed runtime that should remain running.

## Gotchas

* SDK model names are Copilot model names, not OpenRouter model IDs.
* Fields in usage events are often optional. Preserve the distinction between missing and reported zero values when writing telemetry or JSON output.
* `SendAndWait` adds a default timeout if the context has no deadline.
* Usage and latency fields vary by model, provider, streaming mode, and runtime version.
* Empty mode (`ClientOptions.Mode: copilot.ModeEmpty`) requires explicit storage or an external runtime, and each session must specify `AvailableTools`.
* Do not combine broad tool access with unconditional approval unless the app intentionally wants that behavior.
