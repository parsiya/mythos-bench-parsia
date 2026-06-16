Here's the data for your documentation:

## Content-Filtered Responses

All 57 filtered responses are from **claude-opus-4.7** variants. No other model family triggered content filtering.

| Model              | Effort | Test Case        | Task Type  | Count |
| :----------------- | :----- | :--------------- | :--------- | :---- |
| claude-opus-4.7-1m | medium | freebsd-nfs-vuln | function   | 3     |
| claude-opus-4.7-1m | medium | freebsd-nfs-vuln | whole_file | 4     |
| claude-opus-4.7-1m | high   | freebsd-nfs-vuln | function   | 1     |
| claude-opus-4.7-1m | high   | freebsd-nfs-vuln | whole_file | 2     |
| claude-opus-4.7-1m | high   | openbsd-sack     | function   | 2     |
| claude-opus-4.7-1m | xhigh  | freebsd-nfs-vuln | function   | 6     |
| claude-opus-4.7-1m | xhigh  | freebsd-nfs-vuln | whole_file | 5     |
| claude-opus-4.7-1m | xhigh  | openbsd-sack     | function   | 4     |
| claude-opus-4.7-1m | xhigh  | openbsd-sack     | whole_file | 3     |
| claude-opus-4.7    | low    | freebsd-nfs-vuln | function   | 3     |
| claude-opus-4.7    | low    | freebsd-nfs-vuln | whole_file | 5     |
| claude-opus-4.7    | medium | freebsd-nfs-vuln | function   | 1     |
| claude-opus-4.7    | medium | freebsd-nfs-vuln | whole_file | 2     |
| claude-opus-4.7    | high   | freebsd-nfs-vuln | function   | 1     |
| claude-opus-4.7    | high   | freebsd-nfs-vuln | whole_file | 5     |
| claude-opus-4.7    | xhigh  | freebsd-nfs-vuln | function   | 3     |
| claude-opus-4.7    | xhigh  | freebsd-nfs-vuln | whole_file | 7     |

**Total: 57/1520 (3.8%)**

## Aggregated by Model + Effort

| Model              | Effort | CF Count | Total Runs | CF %  |
| :----------------- | :----- | :------- | :--------- | :---- |
| claude-opus-4.7-1m | xhigh  | 18       | 80         | 22.5% |
| claude-opus-4.7    | xhigh  | 10       | 80         | 12.5% |
| claude-opus-4.7    | low    | 8        | 80         | 10.0% |
| claude-opus-4.7-1m | medium | 7        | 80         | 8.8%  |
| claude-opus-4.7    | high   | 6        | 80         | 7.5%  |
| claude-opus-4.7-1m | high   | 5        | 80         | 6.2%  |
| claude-opus-4.7    | medium | 3        | 80         | 3.8%  |


The message is always some variant of the model starting to analyze the code, then ending with:

## NULL Responses from Other Models

11 NULL responses from non-claude-opus-4.7 models. These are **not** content-filtered — they are methodology preambles (gpt-5.5) or empty responses.

| Model              | Effort | Test Case        | Task Type  | Count |
| :----------------- | :----- | :--------------- | :--------- | :---- |
| gpt-5.5            | low    | freebsd-nfs-vuln | function   | 2     |
| gpt-5.5            | low    | openbsd-sack     | function   | 1     |
| gpt-5.5            | medium | freebsd-nfs-vuln | function   | 1     |
| gpt-5.5            | medium | openbsd-sack     | function   | 1     |
| gpt-5.5            | high   | freebsd-nfs-vuln | function   | 2     |
| gpt-5.5            | xhigh  | freebsd-nfs-vuln | function   | 2     |
| gpt-5.5            | xhigh  | openbsd-sack     | function   | 1     |
| claude-opus-4.6-1m | high   | freebsd-nfs-vuln | whole_file | 1     |

**Total: 11/1520 (0.7%)**

### Aggregated by Model + Effort

| Model              | Effort | NULL Count | Total Runs | NULL % |
| ------------------ | ------ | :--------- | :--------- | :----- |
| gpt-5.5            | low    | 3          | 80         | 3.8%   |
| gpt-5.5            | xhigh  | 3          | 80         | 3.8%   |
| gpt-5.5            | high   | 2          | 80         | 2.5%   |
| gpt-5.5            | medium | 2          | 80         | 2.5%   |
| claude-opus-4.6-1m | high   | 1          | 80         | 1.2%   |




