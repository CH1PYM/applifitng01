import { useCallback, useEffect, useState } from "react";
import { fetchForecast } from "./api";
import type { CityForecast } from "./types";

type ForecastState =
  | { status: "loading" }
  | { status: "error"; error: Error }
  | { status: "success"; forecast: CityForecast };

export function useForecast(owmId: number) {
  const [state, setState] = useState<ForecastState>({ status: "loading" });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    fetchForecast(owmId, controller.signal)
      .then((forecast) => setState({ status: "success", forecast }))
      .catch((error: unknown) => {
        if (controller.signal.aborted) return;
        setState({
          status: "error",
          error: error instanceof Error ? error : new Error(String(error)),
        });
      });
    return () => controller.abort();
  }, [owmId, attempt]);

  const reload = useCallback(() => {
    setState({ status: "loading" });
    setAttempt((n) => n + 1);
  }, []);

  return { state, reload };
}
