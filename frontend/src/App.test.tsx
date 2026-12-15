import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import App from "./App";
import { city } from "./test/fixtures";

function jsonResponse(body: unknown, status = 200, contentType = "application/json") {
  return new Response(JSON.stringify(body), { status, headers: { "content-type": contentType } });
}

describe("App", () => {
  it("loads cities from the backend", async () => {
    const fetchMock = vi
      .spyOn(globalThis, "fetch")
      .mockResolvedValue(jsonResponse([city(), city({ id: 2, name: "Dubai", country: "AE" })]));

    render(<App />);

    expect(screen.getByRole("status")).toHaveTextContent("Loading");
    expect(await screen.findByRole("article", { name: /Dubai/ })).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith("/api/cities", expect.anything());
  });

  it("shows the problem detail and can retry", async () => {
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(
        jsonResponse(
          { type: "/problems/http-error", title: "Bad Gateway", status: 502, detail: "Upstream down." },
          502,
          "application/problem+json",
        ),
      )
      .mockResolvedValueOnce(jsonResponse([city()]));

    render(<App />);

    expect(await screen.findByRole("alert")).toHaveTextContent("Upstream down.");
    await userEvent.click(screen.getByRole("button", { name: "Try again" }));
    expect(await screen.findByRole("article", { name: /Prague/ })).toBeInTheDocument();
  });

  it("says so when no cities are saved", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(jsonResponse([]));

    render(<App />);

    expect(await screen.findByText("No saved cities yet.")).toBeInTheDocument();
  });
});
