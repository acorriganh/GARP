// Verify ordered witness-exclusion trees using uniqueness of reduced ratios.
#include <bitset>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>

constexpr int limit = 256;
using Mask = std::bitset<limit + 1>;

int read_integer() {
    int value;
    if (!(std::cin >> value)) throw std::runtime_error("missing or noninteger record field");
    return value;
}

class Proof {
    int n;
    int base;
    std::vector<std::vector<int>> ratio;
    std::vector<unsigned char> used;
    std::vector<std::uint64_t> seen;
    std::uint64_t stamp = 0;
    std::vector<int> chosen;
    Mask selected;
    Mask windows;
    std::vector<int> trace;
    std::size_t next = 0;

    bool admissible(int x) {
        ++stamp;
        for (int y : chosen) {
            const int key = ratio[x][y];
            if (used[key] || seen[key] == stamp) return false;
            seen[key] = stamp;
        }
        return true;
    }

    void mark(int x, bool adding) {
        if (!adding) chosen.pop_back();
        for (int y : chosen) used[ratio[x][y]] = adding;
        selected.set(x, adding);
        if (adding) chosen.push_back(x);
    }

    void close(Mask excluded) {
        if (next == trace.size()) throw std::runtime_error("missing branch");
        const int start = trace[next++];
        if (!windows[start]) throw std::runtime_error("window outside declared system");
        for (int x = start; x < start + 4; ++x)
            if (selected[x]) throw std::runtime_error("window was already hit");
        for (int x = start; x < start + 4; ++x) {
            if (excluded[x] || !admissible(x)) continue;
            mark(x, true);
            close(excluded);
            mark(x, false);
            excluded.set(x);
        }
    }

public:
    explicit Proof(int domain) : n(domain), base(n + 1), ratio(base, std::vector<int>(base)),
                                 used(base * base), seen(base * base) {
        for (int a = 1; a < n; ++a)
            for (int b = a + 1; b <= n; ++b) {
                int g = std::gcd(a, b);
                ratio[a][b] = ratio[b][a] = (b / g) * base + a / g;
            }
    }

    std::size_t verify() {
        const int required_count = read_integer();
        const int window_count = read_integer();
        const int tree_count = read_integer();
        if (required_count < 1 || required_count > n || window_count < 1 ||
            window_count > n - 5 || tree_count < 1)
            throw std::runtime_error("bad record sizes");
        for (int i = 0; i < required_count; ++i) {
            int x = read_integer();
            if (x < 1 || x > n || selected[x] || !admissible(x))
                throw std::runtime_error("invalid root");
            mark(x, true);
        }
        for (int i = 0; i < window_count; ++i) {
            int start = read_integer();
            if (start < 2 || start > n - 4 || windows[start])
                throw std::runtime_error("invalid declared window");
            windows.set(start);
        }
        trace.reserve(tree_count);
        for (int i = 0; i < tree_count; ++i) {
            int start = read_integer();
            if (start < 2 || start > n - 4)
                throw std::runtime_error("invalid proof window");
            trace.push_back(start);
        }
        close({});
        if (next != trace.size()) throw std::runtime_error("surplus proof nodes");
        return next;
    }
};

int main() {
    try {
        int n;
        std::cin >> std::ws;
        while (std::cin.peek() != std::char_traits<char>::eof()) {
            n = read_integer();
            if (n < 6 || n > limit) throw std::runtime_error("bad domain");
            std::cout << Proof(n).verify() << '\n';
            std::cin >> std::ws;
        }
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 2;
    }
}
