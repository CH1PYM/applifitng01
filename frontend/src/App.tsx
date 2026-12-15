import { CityWeatherCard } from "./features/cities/components/CityWeatherCard";
import { useCities } from "./features/cities/useCities";

function App() {
  const { state, reload } = useCities();

  return (
    <main className="min-h-screen w-full bg-gray-100 px-4 py-8">
      <div className="mx-auto max-w-7xl">
        <h1 className="mb-6 text-3xl font-bold text-gray-900">Weather dashboard</h1>

        {state.status === "loading" && (
          <p role="status" className="text-gray-600">
            Loading weather…
          </p>
        )}

        {state.status === "error" && (
          <div role="alert" className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-800">
            <p>Could not load cities: {state.error.message}</p>
            <button
              type="button"
              onClick={reload}
              className="mt-2 rounded bg-red-600 px-3 py-1 font-medium text-white hover:bg-red-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-600"
            >
              Try again
            </button>
          </div>
        )}

        {state.status === "success" &&
          (state.cities.length === 0 ? (
            <p className="text-gray-600">No saved cities yet.</p>
          ) : (
            <ul className="grid grid-cols-1 gap-x-2 gap-y-4 sm:grid-cols-2 md:grid-cols-3">
              {state.cities.map((city) => (
                <li key={city.id}>
                  <CityWeatherCard city={city} />
                </li>
              ))}
            </ul>
          ))}
      </div>
    </main>
  );
}

export default App;
