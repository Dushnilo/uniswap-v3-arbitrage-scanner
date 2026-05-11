from collections import defaultdict


def generate_routes(all_pools, start_token="USDC", min_steps=3, max_steps=5):
    """
    Генерирует все возможные связки обмена на основе списка доступных пулов.
    """
    adj = defaultdict(list)
    for ticker in all_pools.keys():
        parts = ticker.split("/")
        if len(parts) != 2:
            continue

        t0 = parts[0].strip()
        t1 = parts[1].split(":")[0].split(" ")[0].strip()

        adj[t0].append((t1, ticker))
        adj[t1].append((t0, ticker))

    all_routes = []

    def find_cycles(current_token, path_tokens, path_tickers):
        if min_steps <= len(path_tokens) <= max_steps:
            for neighbor, ticker in adj[current_token]:
                if neighbor == start_token:
                    all_routes.append(
                        (path_tokens + [start_token], path_tickers + [ticker])
                        )

        if len(path_tokens) < max_steps:
            for neighbor, ticker in adj[current_token]:
                if neighbor not in path_tokens:
                    find_cycles(
                        neighbor,
                        path_tokens + [neighbor],
                        path_tickers + [ticker]
                    )

    find_cycles(start_token, [start_token], [])
    return all_routes


def build_route_map(route_data):
    """Строим данные так, чтобы в цикле расчетов не было поиска."""
    prepared_routes = []
    pair_to_routes = defaultdict(list)

    for i, (tokens, tickers) in enumerate(route_data):
        optimized_path = []
        for j in range(len(tokens) - 1):
            t_in = tokens[j]
            ticker = tickers[j]

            optimized_path.append({"ticker": ticker, "t_in": t_in})

        prepared_routes.append(optimized_path)
        for step in optimized_path:
            pair_to_routes[step["ticker"]].append(i)

    return prepared_routes, pair_to_routes
