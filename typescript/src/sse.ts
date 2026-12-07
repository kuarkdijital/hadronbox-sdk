/**
 * Server-Sent Events parsing for the command output stream: `event:` + `data:` lines, a blank line ends an event, `:`
 * comment lines (the `: ping` heartbeat) are ignored.
 */

/** Request header that asks for exact output (every `data` is a JSON string); the answer confirms it. */
export const SSE_DATA_ENCODING_HEADER = 'X-Sse-Data-Encoding';

/** `json` = exact; `escaped` = the older form where line breaks are written as the two characters `\n`. */
export type SseDataEncoding = 'json' | 'escaped';

export interface ServerSentEvent {
  /** `stdout`, `stderr`, `exit` or `error` for command output (`message` when the event had no name). */
  readonly event: string;
  readonly data: string;
}

/** The encoding the answer confirmed (`json`), or `escaped`. */
export function streamEncoding(headers: Pick<Headers, 'get'>): SseDataEncoding {
  return headers.get('x-sse-data-encoding')?.trim().toLowerCase() === 'json' ? 'json' : 'escaped';
}

export function decodeData(raw: string, encoding: SseDataEncoding): string {
  if (encoding === 'escaped') return raw.replace(/\\n/g, '\n');
  try {
    const value: unknown = JSON.parse(raw);
    return typeof value === 'string' ? value : raw;
  } catch {
    return raw;
  }
}

/** Incremental parser: feed it lines without line breaks; returns an event when a blank line closes one. */
export class SseParser {
  #event = 'message';
  #data: string[] = [];

  constructor(readonly encoding: SseDataEncoding = 'json') {}

  feed(line: string): ServerSentEvent | undefined {
    if (line === '') {
      const event =
        this.#data.length > 0
          ? { event: this.#event, data: decodeData(this.#data.join('\n'), this.encoding) }
          : undefined;
      this.#event = 'message';
      this.#data = [];
      return event;
    }
    if (line.startsWith(':')) return undefined;
    const colon = line.indexOf(':');
    const field = colon === -1 ? line : line.slice(0, colon);
    let value = colon === -1 ? '' : line.slice(colon + 1);
    if (value.startsWith(' ')) value = value.slice(1);
    if (field === 'event') this.#event = value.trim();
    else if (field === 'data') this.#data.push(value);
    return undefined;
  }

  /** End of stream: an event that was not closed by a blank line. */
  flush(): ServerSentEvent | undefined {
    return this.feed('');
  }
}

/** Decoded lines of a byte stream as they arrive (CRLF and LF; a last line without a break is yielded too). */
export async function* readLines(body: ReadableStream<Uint8Array> | null): AsyncGenerator<string> {
  if (body === null) return;
  const reader = body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';
  try {
    for (;;) {
      const { done, value } = await reader.read();
      buffer += done ? decoder.decode() : decoder.decode(value, { stream: true });
      let newline = buffer.indexOf('\n');
      while (newline !== -1) {
        yield buffer.slice(0, newline).replace(/\r$/, '');
        buffer = buffer.slice(newline + 1);
        newline = buffer.indexOf('\n');
      }
      if (done) break;
    }
    if (buffer !== '') yield buffer.replace(/\r$/, '');
  } finally {
    await reader.cancel().catch(() => undefined);
  }
}

/** Events of an output stream body (`response.body` of `sandboxes.streamOutput`). */
export async function* readEvents(
  body: ReadableStream<Uint8Array> | null,
  encoding: SseDataEncoding = 'json',
): AsyncGenerator<ServerSentEvent> {
  const parser = new SseParser(encoding);
  for await (const line of readLines(body)) {
    const event = parser.feed(line);
    if (event) yield event;
  }
  const last = parser.flush();
  if (last) yield last;
}
