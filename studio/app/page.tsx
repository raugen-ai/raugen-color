"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import {
  MenuBar,
  Header,
  Icon,
  ToolButton,
  ToolGroup,
  RibbonTabs,
  PanelHeading,
  DocumentTab,
  ExportMenu,
  ErrorNotice,
  type IconName,
} from "./workspace";

type Tool = { id: string; group: string; title: string; description: string };
type LibraryItem = { name: string; hex?: string; colors?: string[]; category?: string; code?: string };
type State = {
  tool: string;
  tools: Tool[];
  colors: string[];
  focus: number;
  base_hue: number;
  mode: string;
  angle: number;
  stops: number[];
  vision: Record<string, string[]>;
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
  contrast: {
    score: number;
    normal_aa: boolean;
    normal_aaa: boolean;
    large_aa: boolean;
    large_aaa: boolean;
  } | null;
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
  const hueRef = useRef<HTMLInputElement>(null);
  useEffect(() => {
    if (hueRef.current && state) hueRef.current.value = String(state.base_hue);
  }, [state?.base_hue, state?.tool]);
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

  const upload = useCallback(
    async (files: FileList | File[]) => {
      const body = new FormData();
      Array.from(files).forEach((file) => body.append("file", file));
      const response = await fetch("/api/open", { method: "POST", body });
      if (!response.ok) {
        setError(await readError(response));
        return;
      }
      const next = await response.json();
      setState(next);
      if (
        !["image-color-picker", "image-color-palette-extractor", "palette-collage-maker"].includes(next.tool)
      )
        await act({ op: "select_tool", id: "image-color-picker" });
    },
    [act],
  );

  const download = useCallback(async (kind: string) => {
    const response = await fetch(`/api/export?kind=${kind}`);
    if (!response.ok) {
      setError(await readError(response));
      return;
    }
    const blob = await response.blob();
    const name =
      response.headers.get("Content-Disposition")?.split("filename=")[1]?.replaceAll('"', "") ||
      `palette.${kind}`;
    const href = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = href;
    link.download = name;
    link.click();
    URL.revokeObjectURL(href);
  }, []);

  if (!state)
    return (
      <div className="app color-app">
        <div className="empty-state">
          <Icon name="palette" size={32} />
          <p>{error || "Opening color workspace…"}</p>
        </div>
      </div>
    );

  const photoTool = ["image-color-picker", "image-color-palette-extractor", "palette-collage-maker"].includes(
    state.tool,
  );
  const libraryTool = ["popular-colors", "popular-color-palettes", "popular-color-gradient"].includes(
    state.tool,
  );
  const groups = [...new Set(state.tools.map((item) => item.group))];
  const groupIcons: Record<string, IconName> = {
    Explore: "grid",
    Create: "palette",
    Gradients: "layers",
    Extract: "image",
    Contrast: "eye",
    Convert: "settings",
  };

  return (
    <div className="app color-app">
      <Header
        product="Color"
        badge="Co"
        documentName={`${tool?.title || "Working palette"} · ${state.colors.length} colors`}
      >
        <ToolButton icon="open" onClick={() => openRef.current?.click()}>
          Open photo
        </ToolButton>
        <ExportMenu
          items={[
            { id: "png", label: "PNG image", detail: "Palette, gradient, or photo collage" },
            { id: "css", label: "CSS stylesheet", detail: "Color variables and gradient" },
            { id: "svg", label: "SVG vector", detail: "Scalable palette swatches" },
            { id: "csv", label: "Contrast report", detail: "All swatch pairs · AA and AAA results" },
            { id: "json", label: "JSON palette", detail: "Color values as structured data" },
            { id: "tailwind", label: "Tailwind colors", detail: "Theme color variables" },
          ]}
          onExport={download}
        />
      </Header>
      <MenuBar
        product="Color"
        file={[
          { label: "Open photo…", icon: "open", onSelect: () => openRef.current?.click() },
          {
            label: "Save palette",
            icon: "save",
            onSelect: () => {
              void act({ op: "save" });
            },
          },
          {
            label: "Export PNG…",
            icon: "export",
            onSelect: () => {
              void download("png");
            },
          },
          {
            label: "Export CSS…",
            icon: "text",
            onSelect: () => {
              void download("css");
            },
          },
        ]}
        edit={[
          {
            label: "Copy colors",
            icon: "copy",
            onSelect: () => {
              navigator.clipboard
                .writeText(state.colors.join(" "))
                .catch(() => setError("Clipboard access is unavailable."));
            },
          },
          {
            label: "Shuffle palette",
            icon: "shuffle",
            onSelect: () => {
              void act({ op: "shuffle" });
            },
          },
          {
            label: "Reset palette",
            icon: "rotate",
            onSelect: () => {
              void act({ op: "reset" });
            },
          },
        ]}
      />
      <RibbonTabs
        tabs={groups.map((group) => ({ id: group, label: group }))}
        value={tool?.group || "Create"}
        onChange={(group) =>
          act({ op: "select_tool", id: state.tools.find((item) => item.group === group)?.id })
        }
      >
        <Icon name="palette" size={13} />
        Color workspace
      </RibbonTabs>
      <div className="toolbar" aria-label="Palette commands">
        <ToolGroup label="Palette">
          <ToolButton icon="save" onClick={() => act({ op: "save" })}>
            Save palette
          </ToolButton>
          <ToolButton
            icon="copy"
            onClick={() =>
              navigator.clipboard
                .writeText(state.colors.join(" "))
                .catch(() =>
                  setError("Clipboard access is unavailable. Export your palette as CSS or JSON instead."),
                )
            }
          >
            Copy colors
          </ToolButton>
        </ToolGroup>
        <ToolGroup label="Create">
          <ToolButton icon="shuffle" onClick={() => act({ op: "shuffle" })}>
            Shuffle
          </ToolButton>
          <ToolButton icon="rotate" onClick={() => act({ op: "reset" })}>
            Reset palette
          </ToolButton>
        </ToolGroup>
        <ToolGroup label="Swatches">
          <ToolButton
            icon="plus"
            disabled={state.colors.length >= 12 || state.tool === "color-gradient-palette-maker"}
            onClick={() => act({ op: "add" })}
          >
            Add color
          </ToolButton>
          <ToolButton
            icon="trash"
            disabled={state.colors.length <= 2 || state.tool === "color-gradient-palette-maker"}
            onClick={() => act({ op: "remove", index: state.focus })}
          >
            Remove
          </ToolButton>
        </ToolGroup>
        <ToolGroup label="Export">
          <ToolButton icon="export" onClick={() => download("png")}>
            Export PNG
          </ToolButton>
          <ToolButton icon="text" onClick={() => download("css")}>
            Export CSS
          </ToolButton>
          <ToolButton icon="export" disabled={state.colors.length < 2} onClick={() => download("csv")}>
            Contrast CSV
          </ToolButton>
        </ToolGroup>
      </div>
      <div className="workspace">
        <nav className="tool-rail" aria-label="Color tools">
          {groups.map((group) => (
            <button
              key={group}
              aria-label={group}
              title={group}
              className={tool?.group === group ? "active" : ""}
              onClick={() =>
                act({ op: "select_tool", id: state.tools.find((item) => item.group === group)?.id })
              }
            >
              <Icon name={groupIcons[group] || "palette"} />
            </button>
          ))}
        </nav>
        <aside className="side" aria-label="Color tools library">
          <PanelHeading>Color tools</PanelHeading>
          {groups.map((group) => (
            <section key={group}>
              <h2 className="tool-category">{group}</h2>
              {state.tools
                .filter((item) => item.group === group)
                .map((item) => (
                  <button
                    key={item.id}
                    className={`item${item.id === state.tool ? " selected" : ""}`}
                    aria-pressed={item.id === state.tool}
                    onClick={() => act({ op: "select_tool", id: item.id })}
                  >
                    <span>
                      {item.title
                        .replace("Popular Color Palettes", "Color palettes")
                        .replace("Popular Color Gradients", "Color gradients")
                        .replace("Popular Colors", "Named colors")
                        .replace("Image Color Palette Extractor", "Extract palette")
                        .replace("Palette Collage Maker", "Photo collage")
                        .replace(" Converter", "")
                        .replace(" Maker", "")
                        .replace("Color Palette Generator", "Palette generator")
                        .replace("Color Contrast Checker", "Contrast checker")}
                    </span>
                  </button>
                ))}
            </section>
          ))}
        </aside>
        <main
          className="viewer"
          onDragOver={(event) => event.preventDefault()}
          onDrop={(event) => {
            event.preventDefault();
            if (event.dataTransfer.files.length) upload(event.dataTransfer.files);
          }}
        >
          <DocumentTab
            name={photoTool ? state.photo || "Photo workspace" : "Working palette"}
            icon="palette"
            detail={`${state.colors.length} swatches · RGB`}
          />
          <div className="color-stage">
            <label className="field compact-tools">
              <span>Color tool</span>
              <select
                value={state.tool}
                onChange={(event) => act({ op: "select_tool", id: event.target.value })}
              >
                {state.tools.map((item) => (
                  <option key={item.id} value={item.id}>
                    {item.title}
                  </option>
                ))}
              </select>
            </label>
            <div className="color-context">
              <span className="eyebrow">{tool?.group}</span>
              <h1>{tool?.title}</h1>
              <p>{tool?.description}</p>
            </div>
            {libraryTool ? (
              <>
                <div className="row">
                  <input
                    value={state.query}
                    placeholder="Search"
                    onChange={(event) =>
                      act({ op: "search", query: event.target.value, category: state.category })
                    }
                  />
                  <select
                    value={state.category}
                    onChange={(event) =>
                      act({ op: "search", query: state.query, category: event.target.value })
                    }
                  >
                    <option value="">All themes</option>
                    {state.categories
                      .filter((item) => item !== "All themes")
                      .map((item) => (
                        <option key={item}>{item}</option>
                      ))}
                  </select>
                </div>
                <div className="library">
                  {state.library.map((item) => (
                    <button
                      key={item.name + (item.hex || "")}
                      onClick={() => act({ op: "apply_library", colors: item.colors || [item.hex] })}
                    >
                      {(item.colors || [item.hex || "#000000"]).map((color) => (
                        <span key={color} className="chip" style={{ background: color }} />
                      ))}
                      {item.name}
                    </button>
                  ))}
                </div>
              </>
            ) : null}
            {state.tool === "color-wheel" || state.tool === "color-palette-generator" ? (
              <div className="row">
                <label className="field">
                  <span>Harmony</span>
                  <select
                    value={state.mode}
                    onChange={(event) => act({ op: "set_mode", mode: event.target.value })}
                  >
                    {state.harmonies.map((item) => (
                      <option key={item}>{item}</option>
                    ))}
                  </select>
                </label>
                <label className="field">
                  <span>Base hue</span>
                  <input
                    type="range"
                    min={0}
                    max={360}
                    ref={hueRef}
                    defaultValue={state.base_hue}
                    onKeyUp={(event) => act({ op: "set_hue", hue: Number(event.currentTarget.value) })}
                    onPointerUp={(event) =>
                      act({ op: "set_hue", hue: Number((event.target as HTMLInputElement).value) })
                    }
                  />
                </label>
                <button onClick={() => act({ op: "generate" })}>Generate palette</button>
              </div>
            ) : null}
            {state.tool === "palette-viewer" ? (
              <label className="field">
                <span>Paste 2 to 12 hex colors</span>
                <textarea value={paste} onChange={(event) => setPaste(event.target.value)} rows={3} />
                <button onClick={() => act({ op: "replace_text", text: paste })}>Preview colors</button>
              </label>
            ) : null}
            {state.tool === "color-gradient-maker" || state.tool === "popular-color-gradient" ? (
              <div className="row">
                <label className="field">
                  <span>Angle</span>
                  <input
                    type="number"
                    value={state.angle}
                    onChange={(event) => act({ op: "set_angle", value: Number(event.target.value) })}
                  />
                </label>
                <label className="field">
                  <span>Radial</span>
                  <input
                    type="checkbox"
                    checked={state.radial}
                    onChange={(event) => act({ op: "set_radial", radial: event.target.checked })}
                  />
                </label>
              </div>
            ) : null}
            {state.tool === "color-gradient-palette-maker" ? (
              <label className="field">
                <span>Steps</span>
                <input
                  type="number"
                  min={2}
                  max={12}
                  value={state.colors.length}
                  onChange={(event) => act({ op: "set_steps", count: Number(event.target.value) })}
                />
              </label>
            ) : null}
            {photoTool ? (
              <>
                <div className="row">
                  <label className="field">
                    <span>Colors</span>
                    <input
                      type="number"
                      min={2}
                      max={12}
                      value={state.amount}
                      onChange={(event) => act({ op: "set_amount", value: Number(event.target.value) })}
                    />
                  </label>
                  <button onClick={() => act({ op: "extract", count: state.amount })}>Extract palette</button>
                  {state.tool === "palette-collage-maker" ? (
                    <select
                      value={state.position}
                      onChange={(event) => act({ op: "set_position", value: event.target.value })}
                    >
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
                      act({
                        op: "sample",
                        x: (event.clientX - box.left) / box.width,
                        y: (event.clientY - box.top) / box.height,
                      });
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
                <p>
                  {state.contrast.score}:1 · AA {state.contrast.normal_aa ? "pass" : "fail"} · AAA{" "}
                  {state.contrast.normal_aaa ? "pass" : "fail"}
                </p>
                <p>
                  Large text AA {state.contrast.large_aa ? "pass" : "fail"} · AAA{" "}
                  {state.contrast.large_aaa ? "pass" : "fail"}
                </p>
              </div>
            ) : null}
            {state.pantone.length ? (
              <div className="library">
                {state.pantone.map((item) => (
                  <button
                    key={item.code}
                    onClick={() => navigator.clipboard.writeText(item.code || item.name)}
                  >
                    <span className="chip" style={{ background: item.hex }} />
                    {item.name} · {item.code}
                  </button>
                ))}
              </div>
            ) : null}
            {state.tool.includes("pantone") ? (
              <div className="row">
                {state.tool.startsWith("hex") ? (
                  <label className="field">
                    <span>HEX</span>
                    <input
                      key={state.values.hex}
                      defaultValue={state.values.hex}
                      onBlur={(event) => act({ op: "edit", color: event.target.value })}
                    />
                  </label>
                ) : null}
                {state.tool.startsWith("rgb")
                  ? state.values.rgb.map((value, index) => (
                      <label key={index} className="field">
                        <span>{["R", "G", "B"][index]}</span>
                        <input
                          key={value}
                          type="number"
                          min={0}
                          max={255}
                          defaultValue={value}
                          onBlur={(event) => {
                            const next = [...state.values.rgb];
                            next[index] = Number(event.target.value);
                            act({ op: "set_rgb", r: next[0], g: next[1], b: next[2] });
                          }}
                        />
                      </label>
                    ))
                  : null}
                {state.tool.startsWith("hsv")
                  ? state.values.hsv.map((value, index) => (
                      <label key={index} className="field">
                        <span>{["H", "S", "V"][index]}</span>
                        <input
                          key={value}
                          type="number"
                          defaultValue={value}
                          onBlur={(event) => {
                            const next = [...state.values.hsv];
                            next[index] = Number(event.target.value);
                            act({ op: "set_hsv", h: next[0], s: next[1], v: next[2] });
                          }}
                        />
                      </label>
                    ))
                  : null}
                {state.tool.startsWith("cmyk")
                  ? state.values.cmyk.map((value, index) => (
                      <label key={index} className="field">
                        <span>{["C", "M", "Y", "K"][index]}</span>
                        <input
                          key={value}
                          type="number"
                          defaultValue={value}
                          onBlur={(event) => {
                            const next = [...state.values.cmyk];
                            next[index] = Number(event.target.value);
                            act({ op: "set_cmyk", c: next[0], m: next[1], y: next[2], k: next[3] });
                          }}
                        />
                      </label>
                    ))
                  : null}
              </div>
            ) : null}
            {!libraryTool && !photoTool && !state.contrast && !state.pantone.length ? (
              <div
                className={`color-artboard ${state.tool === "color-gradient-maker" ? "gradient-artboard" : ""}`}
                style={state.tool === "color-gradient-maker" ? { background: state.css } : undefined}
                aria-label="Palette preview"
              >
                {state.tool !== "color-gradient-maker" &&
                  state.colors.map((color, index) => {
                    const channels = color
                      .slice(1)
                      .match(/../g)!
                      .map((value) => parseInt(value, 16));
                    const light = channels[0] * 0.299 + channels[1] * 0.587 + channels[2] * 0.114 > 155;
                    return (
                      <button
                        key={index}
                        style={{ background: color, color: light ? "#222" : "#fff" }}
                        aria-label={`Select ${color}`}
                        onClick={() => act({ op: "focus", index })}
                      >
                        <span>{String(index + 1).padStart(2, "0")}</span>
                        <strong>{color}</strong>
                      </button>
                    );
                  })}
              </div>
            ) : null}
            {state.tool === "palette-collage-maker" ? (
              <img src={`/api/preview?v=${state.revision}`} alt="Collage preview" />
            ) : null}
          </div>
          <div className="canvas-footer">
            <span>
              {state.colors.length} colors · Selected swatch {state.focus + 1}
            </span>
            <span>RGB / HEX</span>
          </div>
        </main>
        <aside className="inspector" aria-label="Palette properties">
          <PanelHeading count={state.colors.length}>Swatches</PanelHeading>
          <div className="panel-body">
            <div className="swatches">
              {state.colors.map((color, index) => (
                <button
                  key={`${color}-${index}`}
                  className={`swatch${index === state.focus ? " selected" : ""}`}
                  style={{ background: color }}
                  onClick={() => act({ op: "focus", index })}
                  title={color}
                  aria-label={`Swatch ${index + 1}: ${color}`}
                  aria-pressed={index === state.focus}
                />
              ))}
            </div>
            {(state.tool === "color-gradient-maker" || state.tool === "popular-color-gradient") && (
              <div className="stop-editor">
                <label className="field">
                  <span>Stop {state.focus + 1} position (%)</span>
                  <input
                    type="number"
                    min={state.stops[state.focus - 1] ?? 0}
                    max={state.stops[state.focus + 1] ?? 100}
                    step="any"
                    key={state.focus + "-" + state.stops.join(",")}
                    defaultValue={+state.stops[state.focus].toFixed(3)}
                    onKeyDown={(e) => {
                      if (e.key === "Enter") e.currentTarget.blur();
                    }}
                    onBlur={(e) => {
                      const v = e.target.valueAsNumber;
                      e.target.value = String(+state.stops[state.focus].toFixed(3));
                      if (Number.isFinite(v))
                        act({
                          op: "set_stops",
                          positions: state.stops.map((n, i) => (i === state.focus ? v : n)),
                        });
                    }}
                  />
                </label>
                <button onClick={() => act({ op: "set_stops", positions: null })}>Space evenly</button>
              </div>
            )}
            <div className="selected-color">
              <span style={{ background: state.colors[state.focus] }} />
              <div>
                <strong>{state.colors[state.focus]}</strong>
                <small>Swatch {state.focus + 1}</small>
              </div>
            </div>
            <label className="field">
              <span>HEX value</span>
              <input
                key={state.focus + state.colors[state.focus]}
                defaultValue={state.colors[state.focus]}
                onBlur={(event) => {
                  if (event.target.value !== state.colors[state.focus])
                    act({ op: "edit", index: state.focus, color: event.target.value });
                }}
              />
            </label>
            <div className="color-values">
              {state.values.rgb.map((value, index) => (
                <div key={index}>
                  <span>{["R", "G", "B"][index]}</span>
                  <strong>{value}</strong>
                </div>
              ))}
            </div>
            <div className="row">
              <button disabled={state.focus === 0} onClick={() => act({ op: "move", offset: -1 })}>
                Move left
              </button>
              <button
                disabled={state.focus === state.colors.length - 1}
                onClick={() => act({ op: "move", offset: 1 })}
              >
                Move right
              </button>
            </div>
          </div>
          <PanelHeading>Color vision preview</PanelHeading>
          <div className="panel-body">
            {Object.entries(state.vision).map(([mode, colors]) => (
              <div className="vision-line" key={mode}>
                <span>{mode}</span>
                {colors.map((color, i) => (
                  <button
                    key={i}
                    aria-label={`${mode} swatch ${i + 1}, ${color}`}
                    title={color}
                    style={{ background: color }}
                    onClick={() => act({ op: "focus", index: i })}
                  />
                ))}
              </div>
            ))}
          </div>
          <PanelHeading count={state.saved.length}>Saved palettes</PanelHeading>
          <div className="panel-body">
            {!state.saved.length && (
              <p className="panel-help">Keep a palette for later with Save palette in the toolbar.</p>
            )}
            {state.saved.map((colors, row) => (
              <div key={row} className="saved-palette">
                <button
                  aria-label={`Load saved palette ${row + 1}`}
                  onClick={() => act({ op: "load_saved", colors })}
                >
                  {colors.map((color, index) => (
                    <span key={index} style={{ background: color }} />
                  ))}
                </button>
                <ToolButton
                  icon="trash"
                  aria-label={`Delete saved palette ${row + 1}`}
                  onClick={() => act({ op: "delete_saved", row })}
                />
              </div>
            ))}
          </div>
        </aside>
      </div>
      <footer className="status">
        <span>
          {tool?.title} · {state.colors.length} swatches
        </span>
        <span>Color workspace · Local editing</span>
      </footer>
      <ErrorNotice message={error} onDismiss={() => setError("")} />
      <input
        ref={openRef}
        hidden
        type="file"
        accept=".png,.jpg,.jpeg,.webp,.gif,.bmp,.tif,.tiff"
        onChange={(event) => event.target.files && upload(event.target.files)}
      />
    </div>
  );
}
