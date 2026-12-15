import { useCallback, useEffect, useState } from "react";
import { fetchCities } from "./api";
import type { CityWithWeather } from "./types";

type CitiesState =
  | { status: "loading" }
  | { status: "error"; error: Error }
  | { status: "success"; cities: CityWithWeather[] };

export function useCities() {
  const [state, setState] = useState<CitiesState>({ status: "loading" });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    fetchCities(controller.signal)
      .then((cities) => setState({ status: "success", cities }))
      .catch((error: unknown) => {
        if (controller.signal.aborted) return;
        setState({
          status: "error",
          error: error instanceof Error ? error : new Error(String(error)),
        });
      });
    return () => controller.abort();
  }, [attempt]);

  const reload = useCallback(() => {
    setState({ status: "loading" });
    setAttempt((n) => n + 1);
  }, []);

  return { state, reload };
}
