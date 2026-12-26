"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { ThemeToggle } from "./theme";

type Tool = { id: string; group: string; title: string; description: string };
type LibraryItem = { name: string; hex?: string; colors?: string[]; category?: string; code?: string };
type State = {
  tool: string;
  tools: Tool[];
  colors: string[];
  focus: number;
  mode: string;
  angle: number;
  radial: boolean;
  amount: number;
  position: string;
  css: string;
  harmonies: string[];
  photo: string | null;
  saved: string[][];
  query: string;
  category: string;
  categories: string[];
  library: LibraryItem[];
  picked: string | null;
  values: { hex: string; rgb: number[]; hsv: number[]; cmyk: number[] };
  contrast: { score: number; normal_aa: boolean; normal_aaa: boolean; large_aa: boolean; large_aaa: boolean } | null;
  pantone: LibraryItem[];
  revision: number;
};

async function readError(response: Response) {
  try {
    const data = await response.json();
    return data.error || response.statusText;
  } catch {
    return response.statusText;
  }
}

export default function Page() {
  const [state, setState] = useState<State | null>(null);
  const [error, setError] = useState("");
  const [paste, setPaste] = useState("");
  const openRef = useRef<HTMLInputElement>(null);
  const tool = state?.tools.find((item) => item.id === state.tool);

  const refresh = useCallback(async () => {
    const response = await fetch("/api/state");
    if (!response.ok) throw new Error(await readError(response));
    setState(await response.json());
  }, []);

  useEffect(() => {
    refresh().catch((err) => setError(String(err.message || err)));
  }, [refresh]);

  const act = useCallback(async (payload: Record<string, unknown>) => {
    setError("");
    const response = await fetch("/api/action", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!response.ok) {
      setError(await readError(response));
      return;
    }
    setState(await response.json());
  }, []);

  const upload = useCallback(async (files: FileList | File[]) => {
    const body = new FormData();
    Array.from(files).forEach((file) => body.append("file", file));
    const response = await fetch("/api/open", { method: "POST", body });
    if (!response.ok) {
      setError(await readError(response));
      return;
    }
    setState(await response.json());
  }, []);

  const download = useCallback(async (kind: string) => {
    const response = await fetch(`/api/export?kind=${kind}`);
    if (!response.ok) {
      setError(await readError(response));
      return;
    }
    const blob = await response.blob();
    const name = response.headers.get("Content-Disposition")?.split("filename=")[1]?.replaceAll('"', "") || `palette.${kind}`;
    const href = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = href;
    link.download = name;
    link.click();
    URL.revokeObjectURL(href);
  }, []);

  if (!state) return <div className="app"><p style={{ padding: 24 }}>{error || "Loading raugen-color…"}</p></div>;

  const photoTool = ["image-color-picker", "image-color-palette-extractor", "palette-collage-maker"].includes(state.tool);
  const libraryTool = ["popular-colors", "popular-color-palettes", "popular-color-gradient"].includes(state.tool);

  return (
    <div className="app">
      <header className="header">
        <div className="brand"><span className="mark">C</span> raugen-color</div>
        <div className="header-end">
          <ThemeToggle />
          <div className="local">Local · this device</div>
        </div>
      </header>
      <div className="toolbar">
        <button className="primary" onClick={() => openRef.current?.click()}>Open photo</button>
        <button onClick={() => act({ op: "save" })}>Save palette</button>
        <button onClick={() => navigator.clipboard.writeText(state.colors.join(" "))}>Copy</button>
        <button onClick={() => act({ op: "shuffle" })}>Shuffle</button>
        <button onClick={() => act({ op: "reset" })}>Reset</button>
        <button onClick={() => download("png")}>Export PNG</button>
        <button onClick={() => download("css")}>CSS</button>
        <button onClick={() => download("tailwind")}>Tailwind</button>
        <button onClick={() => download("json")}>JSON</button>
        <button onClick={() => download("svg")}>SVG</button>
      </div>
      <div className="workspace">
        <aside className="side">
          <h2>Tools</h2>
          {state.tools.map((item) => (
            <button key={item.id} className={`item${item.id === state.tool ? " selected" : ""}`} onClick={() => act({ op: "select_tool", id: item.id })}>
              {item.title}<br /><small>{item.group}</small>
            </button>
          ))}
        </aside>
        <main
          className="preview"
          onDragOver={(event) => event.preventDefault()}
          onDrop={(event) => {
            event.preventDefault();
            if (event.dataTransfer.files.length) upload(event.dataTransfer.files);
          }}
        >
          <h2>{tool?.title}</h2>
          <p>{tool?.description}</p>
          {libraryTool ? (
            <>
              <div className="row">
                <input value={state.query} placeholder="Search" onChange={(event) => act({ op: "search", query: event.target.value, category: state.category })} />
                <select value={state.category} onChange={(event) => act({ op: "search", query: state.query, category: event.target.value })}>
                  <option value="">All themes</option>
                  {state.categories.filter((item) => item !== "All themes").map((item) => <option key={item}>{item}</option>)}
                </select>
              </div>
              <div className="library">
                {state.library.map((item) => (
                  <button key={item.name + (item.hex || "")} onClick={() => act({ op: "apply_library", colors: item.colors || [item.hex] })}>
                    {(item.colors || [item.hex || "#000000"]).map((color) => <span key={color} className="chip" style={{ background: color }} />)}
                    {item.name}
                  </button>
                ))}
              </div>
            </>
          ) : null}
          {state.tool === "color-wheel" || state.tool === "color-palette-generator" ? (
            <div className="row">
              <label className="field"><span>Harmony</span>
                <select value={state.mode} onChange={(event) => act({ op: "set_mode", mode: event.target.value })}>
                  {state.harmonies.map((item) => <option key={item}>{item}</option>)}
                </select>
              </label>
              <label className="field"><span>Hue</span>
                <input type="range" min={0} max={360} defaultValue={state.values.hsv[0]} onMouseUp={(event) => act({ op: "set_hue", hue: Number((event.target as HTMLInputElement).value) })} />
              </label>
              <button onClick={() => act({ op: "generate" })}>Generate palette</button>
            </div>
          ) : null}
          {state.tool === "palette-viewer" ? (
            <label className="field"><span>Paste 2 to 12 hex colors</span>
              <textarea value={paste} onChange={(event) => setPaste(event.target.value)} rows={3} />
              <button onClick={() => act({ op: "replace_text", text: paste })}>Preview colors</button>
            </label>
          ) : null}
          {state.tool === "color-gradient-maker" || state.tool === "popular-color-gradient" ? (
            <div className="row">
              <label className="field"><span>Angle</span>
                <input type="number" value={state.angle} onChange={(event) => act({ op: "set_angle", value: Number(event.target.value) })} />
              </label>
              <label className="field"><span>Radial</span>
                <input type="checkbox" checked={state.radial} onChange={(event) => act({ op: "set_radial", radial: event.target.checked })} />
              </label>
            </div>
          ) : null}
          {state.tool === "color-gradient-palette-maker" ? (
            <label className="field"><span>Steps</span>
              <input type="number" min={2} max={12} value={state.colors.length} onChange={(event) => act({ op: "set_steps", count: Number(event.target.value) })} />
            </label>
          ) : null}
          {photoTool ? (
            <>
              <div className="row">
                <label className="field"><span>Colors</span>
                  <input type="number" min={2} max={12} value={state.amount} onChange={(event) => act({ op: "set_amount", value: Number(event.target.value) })} />
                </label>
                <button onClick={() => act({ op: "extract", count: state.amount })}>Extract palette</button>
                {state.tool === "palette-collage-maker" ? (
                  <select value={state.position} onChange={(event) => act({ op: "set_position", value: event.target.value })}>
                    <option>Bottom</option>
                    <option>Right</option>
                  </select>
                ) : null}
              </div>
              {state.photo ? (
                <img
                  src={`/api/photo?v=${state.revision}`}
                  alt={state.photo}
                  onClick={(event) => {
                    const box = event.currentTarget.getBoundingClientRect();
                    act({ op: "sample", x: (event.clientX - box.left) / box.width, y: (event.clientY - box.top) / box.height });
                  }}
                />
              ) : null}
              {state.picked ? <p>Sampled {state.picked}</p> : null}
            </>
          ) : null}
          {state.contrast ? (
            <div className="contrast" style={{ background: state.colors[1], color: state.colors[0] }}>
              <h1>Contrast sample</h1>
              <p>The first swatch is text. The second swatch is the background.</p>
              <p>{state.contrast.score}:1 · AA {state.contrast.normal_aa ? "pass" : "fail"} · AAA {state.contrast.normal_aaa ? "pass" : "fail"}</p>
              <p>Large text AA {state.contrast.large_aa ? "pass" : "fail"} · AAA {state.contrast.large_aaa ? "pass" : "fail"}</p>
            </div>
          ) : null}
          {state.pantone.length ? (
            <div className="library">
              {state.pantone.map((item) => (
                <button key={item.code} onClick={() => navigator.clipboard.writeText(item.code || item.name)}>
                  <span className="chip" style={{ background: item.hex }} />
                  {item.name} · {item.code}
                </button>
              ))}
            </div>
          ) : null}
          {state.tool.includes("pantone") ? (
            <div className="row">
              {state.tool.startsWith("hex") ? (
                <label className="field"><span>HEX</span>
                  <input defaultValue={state.values.hex} onBlur={(event) => act({ op: "edit", color: event.target.value })} />
                </label>
              ) : null}
              {state.tool.startsWith("rgb") ? state.values.rgb.map((value, index) => (
                <label key={index} className="field"><span>{["R", "G", "B"][index]}</span>
                  <input type="number" min={0} max={255} defaultValue={value} onBlur={(event) => {
                    const next = [...state.values.rgb];
                    next[index] = Number(event.target.value);
                    act({ op: "set_rgb", r: next[0], g: next[1], b: next[2] });
                  }} />
                </label>
              )) : null}
              {state.tool.startsWith("hsv") ? state.values.hsv.map((value, index) => (
                <label key={index} className="field"><span>{["H", "S", "V"][index]}</span>
                  <input type="number" defaultValue={value} onBlur={(event) => {
                    const next = [...state.values.hsv];
                    next[index] = Number(event.target.value);
                    act({ op: "set_hsv", h: next[0], s: next[1], v: next[2] });
                  }} />
                </label>
              )) : null}
              {state.tool.startsWith("cmyk") ? state.values.cmyk.map((value, index) => (
                <label key={index} className="field"><span>{["C", "M", "Y", "K"][index]}</span>
                  <input type="number" defaultValue={value} onBlur={(event) => {
                    const next = [...state.values.cmyk];
                    next[index] = Number(event.target.value);
                    act({ op: "set_cmyk", c: next[0], m: next[1], y: next[2], k: next[3] });
                  }} />
                </label>
              )) : null}
            </div>
          ) : null}
          {!libraryTool && !photoTool && !state.contrast && !state.pantone.length ? (
            <img src={`/api/preview?v=${state.revision}`} alt="Palette preview" />
          ) : null}
          {state.tool === "palette-collage-maker" ? <img src={`/api/preview?v=${state.revision}`} alt="Collage preview" /> : null}
        </main>
        <aside className="inspector">
          <h2>Working palette</h2>
          <div className="swatches">
            {state.colors.map((color, index) => (
              <button key={`${color}-${index}`} className={`swatch${index === state.focus ? " selected" : ""}`} style={{ background: color }} onClick={() => act({ op: "focus", index })} title={color} />
            ))}
          </div>
          <label className="field"><span>Hex</span>
            <input defaultValue={state.colors[state.focus]} onBlur={(event) => act({ op: "edit", index: state.focus, color: event.target.value })} />
          </label>
          <div className="row">
            <button onClick={() => act({ op: "add" })}>Add</button>
            <button onClick={() => act({ op: "remove", index: state.focus })}>Remove</button>
            <button onClick={() => act({ op: "move", offset: -1 })}>Left</button>
            <button onClick={() => act({ op: "move", offset: 1 })}>Right</button>
          </div>
          <h2>Saved palettes</h2>
          {state.saved.map((colors, row) => (
            <div key={row} className="row" style={{ marginBottom: 8 }}>
              <button onClick={() => act({ op: "load_saved", colors })}>
                {colors.map((color) => <span key={color} className="chip" style={{ background: color }} />)}
              </button>
              <button onClick={() => act({ op: "delete_saved", row })}>Delete</button>
            </div>
          ))}
        </aside>
      </div>
      <footer className="status">
        <span>{tool?.title} · {state.colors.length} swatches</span>
        <span className={error ? "error" : ""}>{error}</span>
      </footer>
      <input ref={openRef} hidden type="file" accept=".png,.jpg,.jpeg,.webp,.gif,.bmp,.tif,.tiff" onChange={(event) => event.target.files && upload(event.target.files)} />
    </div>
  );
}
