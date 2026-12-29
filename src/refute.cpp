// Primary refuter. Build the catalogue, prices and singleton exclusions once.
// Reuse ONLY completed lower-depth results across all requested roots.
// Build with a C++14 compiler. Only the standard library is used.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

namespace proof {
using std::string;
using std::uint16_t;
using std::uint32_t;
using std::uint64_t;
using std::vector;
using Rect = uint16_t;
using State = vector<Rect>;
// Bounds of the shared table, including the auxiliary shapes.
constexpr int A = 113, B = 92;
constexpr int D = B + 1, S = (A + 1) * D;
static_assert(A >= 110 && A >= B && B >= 55 && S < 65536, "rectangle encoding");
static_assert(sizeof(int) >= 4, "32-bit int required");
constexpr int MAXP = 72;
constexpr uint32_t C = 100000000;
constexpr int pow3[] = {1, 3, 9, 27, 81, 243, 729, 2187, 6561, 19683, 59049};
constexpr Rect unit = D + 1;
void check(bool ok, const string &msg) {
    if (!ok)
        throw std::runtime_error(msg);
}
int n(Rect r) {
    return r / D;
}
int m(Rect r) {
    return r % D;
}
int area(Rect r) {
    return n(r) * m(r);
}
Rect rect(int a, int b) {
    return (a && b) ? Rect(std::max(a, b) * D + std::min(a, b)) : 0;
}
string label(const State &s) {
    string a;
    for (Rect r : s)
        a += (a.empty() ? "" : ",") + std::to_string(n(r)) + "x" + std::to_string(m(r));
    return a;
}
bool heavier(Rect x, Rect y) {
    return area(x) != area(y) ? area(x) > area(y) : x > y;
}
struct Hash {
    size_t operator()(const State &s) const {
        size_t h = 1;
        for (Rect r : s)
            h = h * 1000003u + r;
        return h;
    }
};
struct Cut {
    Rect a, b, x, y; // two pure rectangles, followed by the two mixed rectangles
};
Cut split(Rect r, int i, int j) {
    int u = n(r) - i, v = m(r) - j;
    return {rect(i, j), rect(u, v), rect(i, v), rect(u, j)};
}
// One representative for each local complement pair. Both orientations
// are considered during joint enumeration. Transpose is allowed for squares.
template <class Fn> void local_cuts(Rect r, Fn fn) {
    for (int i = (n(r) + 1) / 2; i <= n(r); ++i)
        for (int j = (2 * i == n(r) ? (m(r) + 1) / 2 : 0); j <= m(r); ++j) {
            if (n(r) == m(r) && (j > i || m(r) - j > i))
                continue;
            fn(split(r, i, j));
        }
}

using Table = std::unordered_map<State, int, Hash>;
struct Small {
    Table id;
    vector<State> states;
    vector<vector<int>> next;
    int rank[S] = {};
    int capacity = 0;
    int append(int i, Rect r) const {
        if (i < 0 || r <= unit)
            return i;
        return rank[r] == 0 ? -1 : next[i][rank[r]];
    }
    void index() {
        int num = 0;
        for (const State &s : states)
            if (s.size() == 1)
                rank[s[0]] = ++num;
        next.assign(states.size(), vector<int>(num + 1, -1));
        for (size_t i = 0; i < states.size(); ++i)
            for (int r = unit + 1; r < S; ++r)
                if (rank[r]) {
                    State s = states[i];
                    s.insert(std::lower_bound(s.begin(), s.end(), r), r);
                    auto t = id.find(s);
                    if (t != id.end())
                        next[i][rank[r]] = t->second;
                }
    }
} small[4];
// At the bottom we really try every split. Child states consist of a
// nonunit multiset index and the total mass, including disjoint unit edges.
struct Bin {
    int id = 0, mass = 0;
};
Bin add(const Small &z, Bin b, Rect r) {
    b.mass += area(r);
    b.id = b.mass > z.capacity ? -1 : z.append(b.id, r);
    return b;
}
vector<Cut> options[9][S];
bool pack(const Small &z, int k, const State &s, int d, Bin a, Bin b, Bin c) {
    if (d < 0)
        return true;
    for (const auto &t : options[k][s[d]]) {
        Bin u = add(z, add(z, c, t.x), t.y);
        if (u.id < 0)
            continue;
        Bin v = add(z, a, t.a), w = add(z, b, t.b);
        if (v.id >= 0 && w.id >= 0 && pack(z, k, s, d - 1, v, w, u))
            return true;
        if (t.a == t.b || (a.id == b.id && a.mass == b.mass))
            continue;
        v = add(z, a, t.b);
        w = add(z, b, t.a);
        if (v.id >= 0 && w.id >= 0 && pack(z, k, s, d - 1, v, w, u))
            return true;
    }
    return false;
}
bool endgame(int k, const State &s) {
    return pack(small[k - 1], k, s, int(s.size()) - 1, {}, {}, {});
}
void extend_small(int k, State &s, int mass, const State &types, size_t start) {
    if (!s.empty() && !endgame(k, s))
        return;
    auto &z = small[k];
    z.id.emplace(s, int(z.states.size()));
    z.states.push_back(s);
    for (size_t i = start; i < types.size(); ++i) {
        Rect r = types[i];
        if (mass + area(r) > z.capacity)
            continue;
        s.push_back(r);
        extend_small(k, s, mass + area(r), types, i);
        s.pop_back();
    }
}
void make_small() {
    for (int k = 0; k <= 3; ++k) {
        State types, s;
        small[k].capacity = pow3[k];
        for (int a = 1; a <= 1 << k; ++a)
            for (int b = 1; b <= a; ++b) {
                Rect r = rect(a, b);
                if (r == unit || area(r) > pow3[k])
                    continue;
                local_cuts(r, [&](Cut c) { options[k][r].push_back(c); });
                types.push_back(r);
            }
        extend_small(k, s, 0, types, 0);
        small[k].index();
        const int census[] = {1, 2, 22, 5616};
        check(int(small[k].states.size()) == census[k], "small-state census mismatch");
        std::cout << "k=" << k << " exact nonunit forests " << small[k].states.size() << '\n';
    }
}

// A label stores additive weights for every rectangle. A k-test strategy
// implies sum of weights <= C, independently for each label at level k.
struct Term {
    int j;
    uint32_t weight;
};
struct Rule {
    vector<Term> pure, mixed;
    uint64_t den = 0;
};
struct Row {
    uint32_t val[MAXP] = {};
};
struct Layer {
    int count = 0;
    Row r[S];
    Rule rule[MAXP];
    bool ok[S] = {};
} L[9];
int read_int(std::istream &f, int lo, int hi) {
    long long x = 0;
    check(bool(f >> x) && x >= lo && x <= hi, "bad coefficient file");
    return int(x);
}
void read_data(const string &file) {
    std::ifstream f(file);
    string token;
    check(bool(f >> token) && token == "QGT1", "cannot read QGT1 weights from " + file);
    State types{unit};
    for (int r = unit + 1; r < S; ++r)
        if (small[3].rank[r])
            types.push_back(r);
    check(types.size() == 18, "bad seed basis");
    auto &base = L[3];
    base.ok[0] = true;
    for (Rect r : types)
        base.ok[r] = true;
    for (int k = 3; k <= 7; k++) {
        read_int(f, k, k);
        auto &h = L[k];
        h.count = read_int(f, 1, MAXP);
        for (int i = 0; i < h.count; i++) {
            if (k == 3) {
                // Normalize the given direction by its ACTUAL maximum over
                // all three-step states. No LP or numerical tolerance here.
                for (Rect r : types)
                    h.r[r].val[i] = read_int(f, 0, 1000000000);
                uint64_t cap = 0;
                for (const State &s : small[3].states) {
                    int left = 27;
                    uint64_t z = 0;
                    for (Rect r : s) {
                        z += h.r[r].val[i];
                        left -= area(r);
                    }
                    z += uint64_t(left) * h.r[unit].val[i];
                    cap = std::max(cap, z);
                }
                check(cap > 0, "zero direction");
                for (Rect r : types)
                    h.r[r].val[i] = uint32_t(uint64_t(h.r[r].val[i]) * C / cap);
            } else {
                Rule &q = h.rule[i];
                int p = L[k - 1].count;
                int len = read_int(f, 1, 2 * p);
                for (int t = 0; t < len; t++) {
                    int j = read_int(f, 0, 2 * p - 1);
                    uint32_t wt = read_int(f, 1, 10000000);
                    q.den += 2ull * wt;
                    if (j < p)
                        q.pure.push_back({j, wt});
                    else
                        q.mixed.push_back({j - p, 2 * wt});
                }
                check(q.den <= 30000000, "excessive coefficient sum");
            }
        }
    }
    check(!(f >> token) && f.eof(), "trailing coefficients or input error");
}
bool pair_ok(int k, Rect a, Rect b) {
    const Layer &l = L[k];
    if (!l.ok[a] || !l.ok[b])
        return false;
    if (!a || !b)
        return true;
    for (int i = 0; i < l.count; i++)
        if (l.r[a].val[i] + l.r[b].val[i] > C)
            return false;
    return true;
}
// Integer floor of the normalized weighted child sum. The reader
// has already doubled the coefficients on the mixed child.
uint32_t charge(int k, const Cut &c, const Rule &q) {
    const auto &r = L[k - 1].r;
    uint64_t d = 0;
    for (Term w : q.pure)
        d += uint64_t(w.weight) * (r[c.a].val[w.j] + r[c.b].val[w.j]);
    for (Term w : q.mixed)
        d += uint64_t(w.weight) * (r[c.x].val[w.j] + r[c.y].val[w.j]);
    return uint32_t(d / q.den);
}
// Inductively construct a superset of the individually feasible rectangles
// and a superset of the local cuts possible inside any successful strategy.
void build(int k) {
    auto &prev = L[k - 1];
    auto &here = L[k];
    int count = 0;
    size_t edges = 0;
    here.ok[0] = true;
    for (int a = 1; a <= std::min(A, 1 << k); ++a)
        for (int b = 1; b <= std::min(a, B); ++b) {
            if (a * b > pow3[k])
                continue;
            Rect r = rect(a, b);
            if ((a > 1 && !here.ok[rect(a - 1, b)]) || (b > 1 && !here.ok[rect(a, b - 1)]))
                continue;
            auto &choices = options[k][r];
            local_cuts(r, [&](Cut c) {
                if (prev.ok[c.a] && prev.ok[c.b] && pair_ok(k - 1, c.x, c.y))
                    choices.push_back(c);
            });
            if (choices.empty())
                continue;
            Row &row = here.r[r];
            for (int i = 0; i < here.count; i++) {
                uint32_t best = 2 * C;
                for (auto &c : choices)
                    best = std::min(best, charge(k, c, here.rule[i]));
                if (best > C)
                    throw std::runtime_error("invalid normalized weight");
                row.val[i] = best;
            }
            here.ok[r] = true;
            count++;
            edges += choices.size();
        }
    std::cout << "k=" << k << " labels " << here.count << " candidate rectangles " << count
              << " cuts " << edges << '\n';
}

// Recursive exclusion. Every 'true' is a proof. A 'false' may simply mean
// the deliberately weaker check on that branch did not settle it.
struct Info {
    uint64_t entered = 0, saved = 0, explored = 0, complete = 0, failed = 0;
} info[10];
std::unordered_map<State, bool, Hash> remembered[8];
bool refute(int k, State s);
uint32_t load_of(int k, const State &s, int *strongest = nullptr) {
    const Layer &h = L[k];
    uint32_t high = 0;
    for (int j = h.count - 1; j >= 0; --j) {
        uint64_t sum = 0;
        for (Rect r : s)
            sum += h.r[r].val[j];
        if (sum > C)
            return C + 1;
        if (sum > high) {
            high = uint32_t(sum);
            if (strongest)
                *strongest = j;
        }
    }
    return high;
}
template <class V> int main_term(const V &v) {
    Term b = {0, 0};
    for (auto t : v)
        if (t.weight > b.weight)
            b = t;
    return b.j;
}
struct Move {
    Cut c;
    uint32_t extra, a, b, mix;
};
struct Search {
    int k, h, p, q, len;
    const State &s;
    vector<vector<Move>> lists;
    vector<Cut> path;
    uint64_t work = 0;
    Search(int level, const State &g)
        : k(level), h(k - 1), len(int(g.size())), s(g), lists(len), path(len) {}
    bool leaf() {
        // The pivot columns are only a speed-up. Check the other
        // inequalities before recursing on one of the children.
        const auto &l = L[h];
        uint32_t hiA = 0, hiB = 0;
        for (int j = l.count - 1; j >= 0; --j) {
            uint32_t a = 0, b = 0, mix = 0;
            for (const Cut &t : path) {
                a += l.r[t.a].val[j];
                b += l.r[t.b].val[j];
                mix += l.r[t.x].val[j] + l.r[t.y].val[j];
            }
            if (a > C || b > C || mix > C)
                return true;
            hiA = std::max(a, hiA);
            hiB = std::max(b, hiB);
        }
        info[k].complete++;
        State a, b, mix;
        for (auto t : path) {
            if (t.a > unit)
                a.push_back(t.a);
            if (t.b > unit)
                b.push_back(t.b);
            if (t.x > unit)
                mix.push_back(t.x);
            if (t.y > unit)
                mix.push_back(t.y);
        }
        if (hiA < hiB)
            a.swap(b);
        if (refute(h, a) || refute(h, b))
            return true;
        return refute(h, mix);
    }
    // Charge above each local minimum is nonnegative. A feasible joint
    // cut cannot spend more than the sum of the remaining slack.
    bool dfs(int i, uint32_t slack, uint32_t a, uint32_t b, uint32_t mix, bool symmetric) {
        const bool last = i + 1 == len;
        for (const auto &x : lists[i]) {
            if (x.extra > slack)
                break;
            ++work;
            if (x.mix > mix)
                continue;
            bool equal = x.c.a == x.c.b;
            if (x.a <= a && x.b <= b) {
                path[i] = x.c;
                if (last ? !leaf()
                         : !dfs(i + 1, slack - x.extra, a - x.a, b - x.b, mix - x.mix,
                                symmetric && equal))
                    return false;
            }
            if (!symmetric && !equal && x.b <= a && x.a <= b) {
                path[i] = {x.c.b, x.c.a, x.c.x, x.c.y};
                if (last ? !leaf()
                         : !dfs(i + 1, slack - x.extra, a - x.b, b - x.a, mix - x.mix, false))
                    return false;
            }
        }
        return true;
    }
    // The two pivot columns p,q are extra necessary prefix constraints.
    bool run(int j, uint32_t slack) {
        const Rule &rule = L[k].rule[j];
        p = main_term(rule.pure);
        q = main_term(rule.mixed);
        const Row *v = L[h].r;
        for (int i = 0; i < len; i++) {
            Rect r = s[i];
            auto &a = lists[i];
            for (const Cut &t : options[k][r]) {
                uint32_t amt = charge(k, t, rule);
                if (amt < L[k].r[r].val[j])
                    throw std::runtime_error("invalid minimum");
                uint32_t extra = amt - L[k].r[r].val[j];
                if (extra <= slack)
                    a.push_back(
                        {t, extra, v[t.a].val[p], v[t.b].val[p], v[t.x].val[q] + v[t.y].val[q]});
            }
            std::sort(a.begin(), a.end(),
                      [](const Move &x, const Move &y) { return x.extra < y.extra; });
        }
        bool ok = dfs(0, slack, C, C, C, true);
        info[k].explored += work;
        return ok;
    }
};

bool refute(int k, State s) {
    info[k].entered++;
    int mass = 0;
    for (Rect r : s) {
        if (!L[k].ok[r])
            return true;
        mass += area(r);
    }
    if (mass > pow3[k])
        return true;
    s.erase(std::remove_if(s.begin(), s.end(), [](Rect r) { return r <= unit; }), s.end());
    if (s.size() < 2)
        return false;
    std::sort(s.begin(), s.end(), heavier);
    auto &mem = remembered[k];
    auto it = mem.find(s);
    if (it != mem.end()) {
        info[k].saved++;
        return it->second;
    }
    int j = 0;
    uint32_t high = load_of(k, s, &j);
    bool ok = high > C;
    // A limit on the number of components can only return unknown.
    if (!ok) {
        if (k == 4) {
            if (s.size() <= 8) {
                State inc(s.rbegin(), s.rend());
                ok = !endgame(4, inc);
            }
        } else if (s.size() <= 8) {
            Search z(k, s);
            ok = z.run(j, C - high);
        }
    }
    mem.emplace(s, ok);
    if (ok)
        info[k].failed++;
    return ok;
}

// Requested auxiliary exclusions. The numerical locations are guided by
// Karpelevitch's Table C.1. None is accepted without a recursive proof.
// Each surviving local cut must have a refuted mixed child.
const State targets[9] = {{},
                          {},
                          {},
                          {},
                          {},
                          {},
                          {rect(51, 5), rect(43, 7), rect(39, 8), rect(34, 10), rect(32, 11),
                           rect(30, 12), rect(26, 14), rect(23, 16)},
                          {rect(110, 5), rect(105, 6), rect(98, 7),  rect(92, 8),  rect(88, 9),
                           rect(83, 10), rect(78, 11), rect(74, 12), rect(70, 13), rect(67, 14),
                           rect(64, 15), rect(61, 16), rect(59, 17), rect(56, 18), rect(54, 19),
                           rect(46, 23), rect(44, 24), rect(42, 25), rect(41, 26), rect(39, 27),
                           rect(38, 28), rect(37, 29)},
                          {rect(77, 40), rect(75, 41), rect(72, 43), rect(70, 44), rect(69, 45),
                           rect(67, 46), rect(66, 47), rect(65, 48), rect(64, 49), rect(62, 50),
                           rect(61, 51), rect(60, 52), rect(59, 53), rect(58, 54), rect(57, 55)}};
void tighten(int k) {
    int checked = 0;
    for (Rect r : targets[k]) {
        check(r > 0 && r < S && n(r) >= m(r) && m(r) > 0, "bad auxiliary shape");
        if (!L[k].ok[r])
            continue;
        for (const Cut &c : options[k][r]) {
            ++checked;
            if (!refute(k - 1, {c.x, c.y}))
                throw std::runtime_error(
                    "unproved auxiliary exclusion at k=" + std::to_string(k) + " " + label({r}));
        }
        // Any rectangle larger on the first side contains this one.
        for (int a = n(r); a <= A; ++a)
            L[k].ok[rect(a, m(r))] = false;
    }
    std::cout << "k=" << k << " verified auxiliary exclusions " << targets[k].size()
              << " mixed obligations " << checked << std::endl;
}
void stats() {
    for (int k = 4; k <= 7; ++k) {
        auto v = info[k];
        std::cout << k << " calls=" << v.entered << " reuse=" << v.saved
                  << " visits=" << v.explored << " splits=" << v.complete
                  << " refuted=" << v.failed << std::endl;
    }
}
uint64_t pairs_tested = 0, pairs_checked = 0;
Table deeper;
// After the first answer 1, independently complementing a local cut
// can only swap its two pure children. Try both relative orientations.
bool eight(Rect x, Rect y, int i, int j, std::ostream &out) {
    if (!x || !y)
        return false;
    const auto &v = L[7];
    for (auto c : options[8][x])
        for (auto d : options[8][y]) {
            ++pairs_tested;
            bool bad = false;
            for (int j = v.count - 1; j >= 0; --j)
                if (v.r[c.x].val[j] + v.r[c.y].val[j] + v.r[d.x].val[j] + v.r[d.y].val[j] > C) {
                    bad = true;
                    break;
                }
            if (bad)
                continue;
            bool same = pair_ok(7, c.a, d.a) && pair_ok(7, c.b, d.b);
            bool rev = pair_ok(7, c.a, d.b) && pair_ok(7, c.b, d.a);
            if (!same && !rev)
                continue;
            ++pairs_checked;
            State g{c.x, c.y, d.x, d.y};
            State key = g;
            std::sort(key.begin(), key.end());
            deeper.emplace(key, 1);
            // Compare actual mixed grandchildren across different encodings.
            out << i << ',' << j;
            for (Rect r : key)
                out << ',' << 128 * n(r) + m(r);
            out << '\n';
            // The mixed child is independent of the relative orientation.
            if (!refute(7, g)) {
                std::cout << "unproved mixed state " << label(g) << std::endl;
                return false;
            }
        }
    return true;
}
// Each output row retains the first cut and the entire sorted depth-7
// multiset (zero slots included). No CSV serves as a premise.
bool root(int a, int b, const string &prefix) {
    check(1 <= b && b <= B && b <= a && a <= A, "root outside shared table");
    std::ofstream roots(prefix + ".csv"), states(prefix + ".states");
    check(roots && states, "cannot create root traces");
    roots << "takeA,takeB,reason,local_products,stage7_obligations\n";
    pairs_tested = pairs_checked = 0;
    deeper.clear();
    int total = 0, viable = 0, remain = 0, hard = 0;
    const auto &z = L[8].ok;
    // At even a the middle row is itself paired by j <-> b-j.
    for (int i = (a + 1) / 2; i <= a; ++i)
        for (int j = (2*i == a ? (b+1)/2 : 0); j <= b; ++j) {
            ++total;
            Cut c = split(rect(a, b), i, j);
            const auto before = pairs_checked, trials = pairs_tested;
            string why = "single";
            if (z[c.a] && z[c.b] && z[c.x] && z[c.y]) {
                ++viable;
                if (!eight(c.x, c.y, i, j, states)) {
                    std::cerr << "unsettled first cut " << i << "," << j << std::endl;
                    ++remain;
                }
                hard += before != pairs_checked;
                why = before == pairs_checked ? "stage8-weight" : "stage7";
            }
            roots << i << ',' << j << ',' << why << ',' << pairs_tested - trials
                  << ',' << pairs_checked - before << '\n';
        }
    roots.close();
    states.close();
    check(roots && states, "incomplete root traces");
    std::cout << "root " << a << "x" << b << " representatives=" << total
              << " retained=" << viable << " recursive=" << hard << " unresolved=" << remain
              << " products=" << pairs_tested << " passed=" << pairs_checked
              << " distinct=" << deeper.size() << std::endl;
    return total == ((a+1)*(b+1)+1)/2 && remain == 0;
}

int dimension(const string &s) {
    check(!s.empty() && s.find_first_not_of("0123456789") == string::npos, "invalid size");
    return std::stoi(s);
}

} // namespace proof

int main(int argc, char **argv) {
    using namespace proof;
    try {
        check(argc >= 5 && (argc-2)%3 == 0, "usage: refute coeff.txt A B prefix [A B prefix ...]");
        make_small();
        read_data(argv[1]);
        for (int k = 4; k <= 8; k++) {
            build(k);
            if (k >= 6)
                tighten(k);
        }
        for (int index = 2; index < argc; index += 3) {
            int a = dimension(argv[index]), b = dimension(argv[index+1]);
            if (!root(a, b, argv[index+2])) {
                std::cerr << "INCONCLUSIVE\n";
                return 1;
            }
            std::cout << "PASS K(" << a << "," << b << ") > 9" << std::endl;
        }
        stats();
        return 0;
    } catch (const std::exception &e) {
        std::cerr << e.what() << '\n';
        return 2;
    }
}
