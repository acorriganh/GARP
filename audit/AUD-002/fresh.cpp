// Independent Boolean feasibility search. It reads no IMPOSSIBLE proof or witness.
#include <algorithm>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

constexpr int maximum_n = 256;
using Mask = std::bitset<maximum_n + 1>;

struct State {
    Mask chosen;
    Mask excluded;
};

class Formula {
    int n;
    int width;
    std::vector<std::vector<std::vector<int>>> exclusions;
    std::vector<Mask> windows;
    std::uint64_t nodes = 0;
    bool limit = false;
    Mask result;

    bool add(State& state, int number) const {
        if (state.excluded[number]) return false;
        state.chosen.set(number);
        for (const auto& remaining : exclusions[number]) {
            int free = 0;
            int candidate = 0;
            for (int x : remaining) {
                if (!state.chosen[x]) {
                    ++free;
                    candidate = x;
                    if (free > 1) break;
                }
            }
            if (free == 0) return false;
            if (free == 1) state.excluded.set(candidate);
        }
        return true;
    }

    bool decide(State state) {
        if (++nodes > 2000000) {
            limit = true;
            return false;
        }
        while (true) {
            std::size_t best_count = maximum_n + 1;
            Mask choice;
            for (const Mask& window : windows) {
                if ((window & state.chosen).any()) continue;
                Mask possible = window & ~state.excluded;
                const auto count = possible.count();
                if (count == 0) return false;
                if (count < best_count) {
                    best_count = count;
                    choice = possible;
                }
            }
            if (choice.none()) {
                result = state.chosen;
                return true;
            }

            // Binary splitting is on a variable, with unit coverage propagated
            // to a fixpoint before any further split.
            int x = 1;
            while (!choice[x]) ++x;
            if (best_count == 1) {
                if (!add(state, x)) return false;
                continue;
            }
            State with = state;
            if (add(with, x) && decide(with)) return true;
            if (limit) return false;
            state.excluded.set(x);
            return decide(state);
        }
    }

public:
    Formula(int domain, int bound) : n(domain), width(bound), exclusions(n + 1) {
        const int base = n + 1;
        std::vector<std::vector<std::pair<int,int>>> ratios(base * base);
        std::set<std::vector<int>> clauses;
        for (int b = 2; b <= n; ++b) {
            for (int a = 1; a < b; ++a) {
                const int g = std::gcd(a, b);
                auto& group = ratios[(b/g)*base + a/g];
                for (auto [c,d] : group) {
                    std::vector<int> edge{a,b,c,d};
                    std::sort(edge.begin(), edge.end());
                    edge.erase(std::unique(edge.begin(),edge.end()),edge.end());
                    clauses.insert(edge);
                }
                group.emplace_back(a,b);
            }
        }
        for (const auto& edge : clauses) {
            for (int x : edge) {
                std::vector<int> tails;
                for (int y : edge) if (x != y) tails.push_back(y);
                exclusions[x].push_back(tails);
            }
        }
        for (int start = 2; width > 0 && start <= n - width; ++start) {
            Mask w;
            for (int x = start; x < start + width; ++x) w.set(x);
            windows.push_back(w);
        }
        Mask nonempty;
        for (int x = 1; x <= n; ++x) nonempty.set(x);
        windows.push_back(nonempty);
    }

    void evaluate(const std::string& id, const std::vector<int>& mandatory, int expected) {
        nodes = 0;
        limit = false;
        result.reset();
        State initial;
        bool consistent = true;
        for (int x : mandatory) {
            if (!add(initial, x)) {
                consistent = false;
                break;
            }
        }
        const bool feasible = consistent && (width == 0 ? n == 1 : decide(initial));
        if (feasible && result.none()) result.set(1);
        std::cout << id << ' ' << (limit ? "node-limit" : feasible ? "feasible" : "infeasible")
                  << ' ' << nodes;
        for (int x = 1; x <= n; ++x) if (result[x]) std::cout << ' ' << x;
        std::cout << std::endl;
        if (!limit && feasible != (expected != 0)) throw std::runtime_error(id);
    }
};

int main() {
    std::string id;
    int n, width, expected, count;
    int last_n = 0, last_width = 0;
    Formula formula(1, 0);
    while (std::cin >> id >> n >> width >> expected >> count) {
        if (n < 1 || n > maximum_n || width < 0 || width > n || count < 0 || count > n)
            return 2;
        std::vector<int> required(count);
        for (int& x : required)
            if (!(std::cin >> x) || x < 1 || x > n) return 2;
        if (n != last_n || width != last_width) {
            formula = Formula(n,width);
            last_n = n;
            last_width = width;
        }
        formula.evaluate(id,required,expected);
    }
}
