// Compact replay with dominance and deferred obligations. See PAPER.md.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
namespace cert {
    static_assert(sizeof(int) >= 4, "32-bit int required");
    using U = uint64_t;
    using R = uint16_t;
    using G = vector<R>;
    constexpr int H = 77, J = 61, W = 128, SZ = (H + 1)*W, columns = 72;
    constexpr U C = 100000000;
    constexpr int cap[10] = {1, 3, 9, 27, 81, 243, 729, 2187, 6561, 19683};

    // Canonical code 128*max+min. Empty shapes collapse to zero.
    inline int X(R r) {
        return r / W;
    }

    inline int Y(R r) {
        return r % W;
    }

    inline int area(R r) {
        return X(r)*Y(r);
    }

    inline R rct(int a, int b) {
        return a*b ? R(W*max(a, b) + min(a, b)) : 0;
    }

    constexpr R unit = W + 1;
    struct Hash {
        size_t operator()(const G& g) const {
            size_t t = g.size();
            for (R r : g) t = 65599*t + r;
            return t;
        }
    };
    using Group = unordered_set<G,Hash>;
    int n = 0, B = 0;
    auto clk = chrono::steady_clock::now();
    double ts() {
        return chrono::duration<double>(chrono::steady_clock::now() - clk).count();
    }

    [[noreturn]] void die(string x) {
        throw runtime_error(x);
    }

    void need(bool b, string s) {
        if (!b) die(s);
    }

    void show(const G& g) {
        for (R r : g) cerr << ' ' << X(r) << 'x' << Y(r);
    }

    int read(ifstream& f, int a, int b) {
        int x = 0;
        if (!(f >> x) || x < a || x > b) die("invalid input");
        return x;
    }

    void finish(ifstream& f) {
        string t;
        if (f >> t || !f.eof()) die("trailing data");
    }

    struct Cut {
        R p, q, l, r;
    };
    struct Cell {
        bool ok = false;
        uint32_t w[columns] = {};
        vector<Cut> opts;
    };
    struct Term {
        int j;
        U scale;
    };
    struct Rule {
        vector<Term> pure, mix;
        U a = 0, b = 0;
        U budget() const {
            return (2*a + b)*C;
        }
    };
    struct Sheet {
        Cell cells[SZ];
        int d = 0;
        Rule rules[columns];
    }  L[9];

    // Representatives modulo global complementation. Later components
    // recover their two possible orientations relative to the first.
    template<class F> void each(R r, F f) {
        for (int i = (X(r) + 1) / 2; i <= X(r); i++) for (int j = 0; j <= Y(r); j++) {
            int u = X(r) - i, v = Y(r) - j;
            if (i == u && j < v) continue;
            f(Cut{rct(i, j), rct(u, v), rct(i, v), rct(u, j)});
        }
    }

    void clean(G& g) {
        g.erase(remove_if(g.begin(), g.end(), [](R r) {
            return r <= unit;
        }), g.end());
        sort(g.begin(), g.end(), greater<R>());
    }

    // The small horizons. Zero components are ignored, units consume area.
    struct Tiny {
        vector<G> states;
        unordered_map<G,int,Hash> number;
        vector<array<int,81>> go;
        void finalize(int k) {
            array<int,81> blank;
            blank.fill( - 1);
            go.assign(states.size(), blank);
            for (const G& g : states) if (g.size() == 1) L[k].cells[g[0]].ok = true;
            L[k].cells[unit].ok = L[k].cells[0].ok = true;
            for (size_t h = 0; h < states.size(); h++) for (const G& g : states) if (g.size() == 1) {
                R r = g.front();
                G t = states[h];
                t.push_back(r);
                clean(t);
                auto p = number.find(t);
                if (p != number.end()) go[h][9*X(r) + Y(r)] = p->second;
            }
        }
    };
    Tiny small[4];
    struct Bin {
        int id = 0, used = 0;
    };
    bool push(int k, Bin& b, R r) {
        b.used += area(r);
        if (b.used > cap[k]) return false;
        if (r > unit) {
            if (X(r) > 8) return false;
            b.id = small[k].go[b.id][9*X(r) + Y(r)];
            if (b.id < 0) return false;
        }
        return true;
    }

    bool possible(int k, const G& g, size_t i, Bin p, Bin q, Bin x) {
        if (i == g.size()) return true;
        for (auto c : L[k].cells[g[i]].opts) {
            Bin z = x;
            if (!push(k - 1, z, c.l) || !push(k - 1, z, c.r)) continue;
            for (int swapIt = 0; swapIt < 2; swapIt++) {
                Bin a = p, b = q;
                if (push(k - 1, a, c.p) && push(k - 1, b, c.q) && possible(k, g, i + 1, a, b, z)) return true;
                if (c.p == c.q || (p.id == q.id && p.used == q.used)) break;
                swap(c.p, c.q);
            }
        }
        return false;
    }

    void catalog(int k, G& g, int remaining, const G& types, size_t start) {
        if (!g.empty() && !possible(k, g, 0, {}, {}, {})) return;
        Tiny& t = small[k];
        t.number.emplace(g, (int) t.states.size());
        t.states.push_back(g);
        for (size_t i = start; i < types.size(); i++) if (area(types[i]) <= remaining) {
            g.push_back(types[i]);
            catalog(k, g, remaining - area(types[i]), types, i);
            g.pop_back();
        }
    }

    void seed() {
        for (int k = 0; k <= 3; k++) {
            G types, g;
            for (int a = 1 << k; a >= 1; a--) for (int b = a; b >= 1; b--) {
                R r = rct(a, b);
                if (r == unit || area(r) > cap[k]) continue;
                each(r, [&](Cut c) {
                    L[k].cells[r].opts.push_back(c);
                });
                types.push_back(r);
            }
            catalog(k, g, cap[k], types, 0);
            small[k].finalize(k);
            cout << "catalog " << k << " states " << small[k].states.size() << endl;
        }
    }

    // Recompute normalization over every seed multiset, including the
    // unused capacity filled with 1x1 components. All prices are rounded down.
    void decode(const string& file) {
        ifstream f(file);
        string marker;
        f >> marker;
        need(marker == "QGT1", "data header");
        for (int k = 3; k <= 7; k++) {
            auto& s = L[k];
            read(f, k, k);
            s.d = read(f, 1, columns);
            for (int j = 0; j < s.d; j++) {
                if (k == 3) {
                    for (int r = unit; r < SZ; r++) if (s.cells[r].ok) s.cells[r].w[j] = read(f, 0, 1000000000);
                    U hi = 0;
                    for (const G& g : small[3].states) {
                        U load = 0;
                        int rem = 27;
                        for (R r : g) {
                            load += s.cells[r].w[j];
                            rem -= area(r);
                        }
                        hi = max(hi, load + U(rem)*s.cells[unit].w[j]);
                    }
                    need(hi > 0, "empty seed");
                    for (auto& r : s.cells) if (r.ok) r.w[j] = C*r.w[j] / hi;
                } else {
                    int m = L[k - 1].d, a = read(f, 1, 2*m);
                    auto& v = s.rules[j];
                    while (a--) {
                        int col = read(f, 0, 2*m - 1);
                        U w = read(f, 1, 10000000);
                        if (col < m) {
                            v.a += w;
                            v.pure.push_back({col, w});
                        }
                        else {
                            v.b += 2*w;
                            v.mix.push_back({col - m, 2*w});
                        }
                    }
                    need(v.a*2 + v.b <= 30000000, "oversize weights");
                }
            }
        }
        finish(f);
    }

    struct Triple {
        U a = 0, b = 0, x = 0;
        U sum() const {
            return a + b + x;
        }
        bool within(const Triple& u) const {
            return a <= u.a && b <= u.b && x <= u.x;
        }
        Triple operator + (const Triple& o) const {
            return {a + o.a, b + o.b, x + o.x};
        }
    };
    Triple eval(int k, const Rule& r, Cut t) {
        const auto& v = L[k - 1].cells;
        Triple a;
        for (Term h : r.pure) {
            a.a += h.scale*v[t.p].w[h.j];
            a.b += h.scale*v[t.q].w[h.j];
        }
        for (Term h : r.mix) a.x += h.scale*(v[t.l].w[h.j] + v[t.r].w[h.j]);
        return a;
    }

    bool pairable(int k, R x, R y) {
        const auto& s = L[k];
        if (!s.cells[x].ok || !s.cells[y].ok) return false;
        for (int j = s.d - 1; j >= 0; j--) if (s.cells[x].w[j] + s.cells[y].w[j] > C) return false;
        return true;
    }

    // If the parent can be searched, some cut has three searchable
    // children. An impossible child eliminates only that cut.
    void generate(int k, R r) {
        Cell& t = L[k].cells[r];
        const auto& v = L[k - 1].cells;
        each(r, [&](Cut c) {
            if (v[c.p].ok && v[c.q].ok && pairable(k - 1, c.l, c.r)) t.opts.push_back(c);
        });
        if (t.opts.empty()) return;
        t.ok = true;
        for (int j = 0; j < L[k].d; j++) {
            const auto& q = L[k].rules[j];
            U lo = q.budget();
            for (auto c : t.opts) lo = min(lo, eval(k, q, c).sum());
            t.w[j] = lo / (2*q.a + q.b);
        }
    }

    void sheet(int k) {
        L[k].cells[0].ok = true;
        int cnt = 0;
        U opts = 0;
        for (int a = 1; a <= min(1 << k, H); a++) for (int b = 1; b <= min(a, J) && a*b <= cap[k]; b++) {
            R r = rct(a, b);
            generate(k, r);
            cnt += L[k].cells[r].ok;
            opts += L[k].cells[r].opts.size();
        }
        cout << "prices " << k << " cells " << cnt << " choices " << opts << " elapsed " << ts() << endl;
    }

    Group claims[8], solved4, open4;
    vector<G> avoid[7][9];
    bool below(const G& g, const G& h) {
        if (g.size() != h.size()) return false;
        for (size_t i = 0; i < g.size(); i++) {
            if (X(g[i]) > X(h[i]) || Y(g[i]) > Y(h[i])) return false;
        }
        return true;
    }

    // An avoidance row may force another child to be tried. A skipped
    // child never counts as refuted. A required but missing child is fatal.
    bool skip(int k, const G& g) {
        if (k >= 7) return false;
        for (const G& h : avoid[k][g.size()]) if (below(g, h)) return true;
        return false;
    }

    void readHints(const string& file) {
        ifstream f(file);
        read(f, n, n);
        for (int k : {5, 6}) {
            read(f, k, k);
            int rows = read(f, 0, 50000);
            for (int i = 0; i < rows; i++) {
                int a = read(f, 2, 8);
                G g;
                while (a--) {
                    R r = read(f, unit + 1, SZ - 1);
                    need(Y(r) > 0 && Y(r) <= X(r), "bad pair");
                    g.push_back(r);
                }
                clean(g);
                avoid[k][g.size()].push_back(g);
            }
        }
        finish(f);
    }

    struct Metrics {
        U switched = 0, checks = 0, leaf = 0, groups = 0, range = 0, raw = 0, peak = 0;
    }

    S[9];
    bool fast(int k, const G& g, int& pivot) {
        const auto& v = L[k].cells;
        int weight = 0;
        for (R r : g) {
            if (!v[r].ok) return true;
            weight += area(r);
        }
        if (weight > cap[k]) return true;
        U maxval = 0;
        pivot = 0;
        for (int i = 0; i < L[k].d; i++) {
            U z = 0;
            for (R r : g) z += v[r].w[i];
            if (z > C) return true;
            if (z > maxval) {
                maxval = z;
                pivot = i;
            }
        }
        return false;
    }

    // Success means a direct exclusion or a new obligation at a lower
    // depth. All deferred obligations must be discharged before success.
    bool target(int k, G g, bool required) {
        int j = 0;
        if (fast(k, g, j)) return true;
        clean(g);
        if (g.size() >= 2 && g.size() <= 8) {
            if (k == 4) {
                if (solved4.count(g)) return true;
                if (open4.count(g)) return false;
                bool good = possible(4, g, 0, {}, {}, {});
                (good ? open4 : solved4).insert(g);
                return !good;
            }
            if (!skip(k, g)) {
                claims[k].insert(g);
                return true;
            }
        }
        if (required) {
            show(g);
            die(" mandatory child missing at " + to_string(k));
        }
        return false;
    }

    vector<G> goals = {
        {}, {}, {}, {}, {}, {},
        {rct(51, 5), rct(43, 7), rct(39, 8), rct(34, 10), rct(32, 11), rct(30, 12), rct(26, 14), rct(23, 16)},
        {rct(74, 12), rct(70, 13), rct(67, 14), rct(64, 15), rct(61, 16), rct(59, 17), rct(56, 18), rct(54, 19),
         rct(46, 23), rct(44, 24), rct(42, 25), rct(41, 26), rct(39, 27), rct(38, 28), rct(37, 29)},
        {rct(67, 46), rct(66, 47), rct(65, 48), rct(64, 49), rct(62, 50), rct(61, 51), rct(60, 52), rct(59, 53), rct(58, 54), rct(57, 55),
         rct(77, 40), rct(75, 41), rct(72, 43), rct(70, 44), rct(69, 45)}
    };

    // Provisional single exclusions only depend on earlier levels.
    // A failing obligation at any depth invalidates the entire replay.
    void boundaries(int k) {
        int count = 0;
        for (R r : goals[k]) {
            if (k == 8) generate(8, r);
            const auto& v = L[k].cells[r];
            if (!v.ok) continue;
            for (Cut t : v.opts) {
                target(k - 1, {t.l, t.r}, true);
                count++;
            }
            if (k < 8) for (int a = X(r); a <= H; a++) for (int b = Y(r); b <= min(J, a); b++) L[k].cells[rct(a, b)].ok = false;
        }
        cout << "bounds " << k << " forwarded " << count << endl;
    }

    bool covered(int a, int b) {
        for (R r : goals[8]) {
            if (max(a, b) >= X(r) && min(a, b) >= Y(r)) return true;
        }
        return false;
    }

    // The first query leaves a pair of rectangles on answer one.
    // For their next query test both alignments of the pure children.
    void root() {
        U base = 0, passed = 0;
        int first = 0, hard = 0;
        for (int i = (n + 1) / 2; i <= n; i++) for (int j = 0; j <= B; j++) {
            if (covered(i, j) || covered(i, B - j)) continue;
            first++;
            need(max(i, max(j, B-j)) <= H && max(j, B-j) <= J, "uncovered root");
            R x = rct(i, B - j), y = rct(n - i, j);
            need(x > 0 && y > 0, "empty half");
            for (R r : {x, y}) if (L[8].cells[r].opts.empty()) generate(8, r);
            const auto& xs = L[8].cells[x].opts;
            const auto& ys = L[8].cells[y].opts;
            bool check = false;
            base += xs.size()*ys.size();
            const auto& w = L[7].cells;
            vector<U> minima(L[7].d, C);
            for (auto b : ys) for (int q = 0; q < L[7].d; q++) minima[q] = min(minima[q], U(w[b.l].w[q]) + w[b.r].w[q]);
            for (Cut a : xs) {
                int q = L[7].d;
                while (q && w[a.l].w[q - 1] + w[a.r].w[q - 1] + minima[q - 1] <= C) q--;
                if (q) continue;
                for (Cut b : ys) {
                    for (q = L[7].d; q > 0; q--) {
                        int col = q - 1;
                        if (U(w[a.l].w[col]) + w[a.r].w[col] + w[b.l].w[col] + w[b.r].w[col] > C) break;
                    }
                    if (q) continue;
                    if ((pairable(7, a.p, b.p) && pairable(7, a.q, b.q)) ||
                    (pairable(7, a.p, b.q) && pairable(7, a.q, b.p))) {
                        check = true;
                        passed++;
                        target(7, {a.l, a.r, b.l, b.r}, true);
                    }
                }
            }
            hard += check;
        }
        cout << "root " << n << " first " << first << " joint " << base << " nontrivial " << hard << " sent " << passed << " elapsed " << ts() << endl;
    }

    int side(const G& g, int j) {
        return j % 2 ? Y(g[j / 2]) : X(g[j / 2]);
    }

    int total(const G& g) {
        int m = 0;
        for (R r : g) m += area(r);
        return m;
    }

    int bottomBit(U b) {
        int i = 0;
        while (!(b&1)) {
            b >>= 1;
            ++i;
        }
        return i;
    }

    // Increasing area ensures any strict smaller witness occurs first.
    // The bit index merely finds a witness. Check its coordinates directly.
    vector<G> minimize(const Group& states) {
        vector<G> result;
        for (int d = 2; d <= 8; d++) {
            vector<G> v;
            for (const auto& g : states) if ((int) g.size() == d) v.push_back(g);
            if (v.empty()) continue;
            sort(v.begin(), v.end(), [](const G& x, const G& y) {
                int a = total(x), b = total(y);
                return a != b ? a < b : x < y;
            });
            const int words = (int)((v.size() + 63) / 64);
            vector<U> m(size_t(2*d)*(H + 1)*words), live(words);
            auto bits = [&](int j, int t) {
                return &m[(size_t(j)*(H + 1) + t)*words];
            };
            for (int j = 0; j < 2*d; j++) {
                for (int i = 0; i < (int) v.size(); i++) bits(j, side(v[i], j))[i / 64] |= U(1) << (i % 64);
                for (int t = 1; t <= H; t++) {
                    for (int w = 0; w < words; w++) bits(j, t)[w] |= bits(j, t - 1)[w];
                }
            }
            for (int i = 0; i < (int) v.size(); i++) {
                const U*rows[16];
                for (int j = 0; j < 2*d; j++) rows[j] = bits(j, side(v[i], j));
                bool hit = false;
                for (int t = 0; t <= i / 64; t++) {
                    U a = live[t];
                    for (int j = 0; j < 2*d && a; j++) a &= rows[j][t];
                    if (a) {
                        int b = 64*t + bottomBit(a);
                        if (b >= i || !below(v[b], v[i])) die("bad domination");
                        hit = true;
                        break;
                    }
                }
                if (!hit) {
                    live[i / 64] |= U(1) << (i % 64);
                    result.push_back(v[i]);
                }
            }
        }
        return result;
    }

    struct Entry {
        Cut c;
        Triple w;
    };
    struct Token {
        Triple partial;
        Cut last[6];
    };

    // Sum the two pure bills and one mixed bill. The slack left after
    // independent minima bounds both local excess and unused budget.
    struct Interval {
        int k, count, split;
        const G& g;
        Metrics& log;
        const Cell*L0;
        const Rule& form;
        U low[9] = {}, rest[9] = {}, tol = 0;
        Triple ceiling;
        vector<Entry> moves[8];
        vector<Token> tail, head;
        struct Trace {
            U a, b, x;
            int pos;
        };
        vector<Trace> order;
        vector<U> index;
        int size = 1;

        // Each active leaf has a <= the current residual. Every internal
        // node stores the least active mixed bill, or an infeasible sentinel.
        void activate(const Trace& point) {
            int j = size + point.pos;
            index[j] = point.x;
            while (j > 1) {
                j /= 2;
                U y = min(index[2*j], index[2*j + 1]);
                if (index[j] == y) break;
                index[j] = y;
            }
        }
        void collect(int node, int first, int last, U limitB, U limitX) {
            ++log.range;
            if (index[node] > limitX || first >= (int) tail.size() || tail[first].partial.b > limitB) return;
            if (last - first == 1) {
                for (int i = split; i < count; i++) path[i] = tail[first].last[i - split];
                if (!proof()) die("uncovered tuple");
                return;
            }
            int mid = first + (last - first) / 2;
            collect(2*node, first, mid, limitB, limitX);
            collect(2*node + 1, mid, last, limitB, limitX);
        }

        // Left a decreases, so the active set only grows. The second
        // coordinate increases along the leaves, allowing interval pruning.
        void sweep() {
            sort(head.begin(), head.end(), [](const Token& x, const Token& y) {
                return x.partial.a > y.partial.a;
            });
            sort(tail.begin(), tail.end(), [](const Token& x, const Token& y) {
                return x.partial.b < y.partial.b;
            });
            int nt = (int) tail.size();
            order.reserve(nt);
            for (int i = 0; i < nt; i++) {
                auto c = tail[i].partial;
                order.push_back({c.a, c.b, c.x, i});
            }
            sort(order.begin(), order.end(), [](const Trace& x, const Trace& y) {
                return x.a < y.a;
            });
            while (size < nt) size *= 2;
            index.assign(size*2, ceiling.x + 1);
            int j = 0;
            for (auto& h : head) {
                U rem = ceiling.a - h.partial.a;
                while (j < nt && order[j].a <= rem) activate(order[j++]);
                for (int i = 0; i < split; i++) path[i] = h.last[i];
                collect(1, 0, size, ceiling.b - h.partial.b, ceiling.x - h.partial.x);
            }
        }
        Cut path[8];
        Interval(int z, const G& in, int j) : k(z), count((int) in.size()), g(in), log(S[z]), L0(L[k - 1].cells), form(L[z].rules[j]) {
            ceiling = {C*form.a, C*form.a, C*form.b};
            split = count >= 4 ? count - 2 : count - 1;
        }

        // Try all child prices before scheduling a descendant. If no
        // descendant can be scheduled, reject the certificate.
        bool proof() {
            ++log.checks;
            U h = 0, t = 0;
            for (int j = L[k - 1].d - 1; j >= 0; j--) {
                U p = 0, q = 0, x = 0;
                for (int a = 0; a < count; a++) {
                    auto c = path[a];
                    p += L0[c.p].w[j];
                    q += L0[c.q].w[j];
                    x += L0[c.l].w[j] + L0[c.r].w[j];
                }
                if (p > C || q > C || x > C) return true;
                h = max(h, p);
                t = max(t, q);
            }
            ++log.leaf;
            G p, q, x;
            for (int i = 0; i < count; i++) {
                auto c = path[i];
                p.push_back(c.p);
                q.push_back(c.q);
                x.push_back(c.l);
                x.push_back(c.r);
            }
            if (h < t) p.swap(q);
            if (target(k - 1, p, false)) return true;
            ++log.switched;
            if (target(k - 1, q, false)) return true;
            if (target(k - 1, x, false)) return true;
            cerr << "uncovered k=" << k << " state";
            show(g);
            cerr << " pure";
            show(p);
            cerr << " other";
            show(q);
            cerr << " mixed";
            show(x);
            cerr << endl;
            return false;
        }
        void makeTail(int d, Triple sum) {
            if (d == count) {
                Token t{};
                t.partial = sum;
                for (int i = split; i < count; i++) t.last[i - split] = path[i];
                tail.push_back(t);
                return;
            }
            for (const auto& e : moves[d]) {
                Triple add = sum + e.w;
                if (add.sum() + rest[d + 1] > rest[split] + tol) break;
                if (!add.within(ceiling)) continue;
                path[d] = e.c;
                makeTail(d + 1, add);
            }
        }
        void walk(int d, Triple sum) {
            if (d == split) {
                ++log.groups;
                if (split <= 2) {
                    Token t{};
                    t.partial = sum;
                    for (int a = 0; a < d; a++) t.last[a] = path[a];
                    head.push_back(t);
                    return;
                }

                // With a large left side, stream it through a scalar interval.
                U hi = ceiling.a - sum.a, lo = hi > tol ? hi - tol : 0;
                auto it = std::lower_bound(tail.begin(), tail.end(), lo, [](const Token& t, U value) {
                    return t.partial.a < value;
                });
                for (; it != tail.end() && it->partial.a <= hi; ++it) {
                    log.range++;
                    if (!(sum + it->partial).within(ceiling)) continue;
                    for (int i = d; i < count; i++) path[i] = it->last[i - split];
                    if (!proof()) die("uncovered tuple");
                }
                return;
            }
            for (const auto& e : moves[d]) {
                Triple next = sum + e.w;
                if (next.sum() + rest[d + 1] > ceiling.sum()) break;
                if (!next.within(ceiling)) continue;
                path[d] = e.c;
                walk(d + 1, next);
            }
        }
        void run() {
            for (int i = 0; i < count; i++) {
                auto& v = moves[i];
                low[i] = ceiling.sum() + 1;
                for (Cut c : L[k].cells[g[i]].opts) {
                    auto t = eval(k, form, c);
                    v.push_back({c, t});
                    low[i] = min(low[i], t.sum());
                    if (i > 0 && c.p != c.q) {
                        swap(c.p, c.q);
                        swap(t.a, t.b);
                        v.push_back({c, t});
                    }
                }
                log.raw += v.size();
            }
            for (int i = count - 1; i >= 0; i--) rest[i] = low[i] + rest[i + 1];
            if (rest[0] > ceiling.sum()) return;
            tol = ceiling.sum() - rest[0];
            for (int i = 0; i < count; i++) {
                auto& v = moves[i];
                v.erase(remove_if(v.begin(), v.end(), [&](Entry e) {
                    return e.w.sum() > low[i] + tol || !e.w.within(ceiling);
                }), v.end());
                if (v.empty()) return;
                sort(v.begin(), v.end(), [](const Entry& a, const Entry& b) {
                    return a.w.sum() < b.w.sum();
                });
            }
            if (count == 4) {
                sort(moves, moves + 4, [](const vector<Entry>& a, const vector<Entry>& b) {
                    return a.size() < b.size();
                });
                swap(moves[1], moves[3]);
                if (moves[0].size()*moves[1].size() > moves[2].size()*moves[3].size()) {
                    swap(moves[0], moves[2]);
                    swap(moves[1], moves[3]);
                }
                for (int i = 3; i >= 0; i--) {
                    low[i] = moves[i].front().w.sum();
                    rest[i] = low[i] + rest[i + 1];
                }
            }
            if (count >= 4 && moves[count - 1].size()*moves[count - 2].size() > 120000) split = count - 1;
            makeTail(split, {});
            if (tail.empty()) return;
            log.peak = max(log.peak, (U) tail.size());
            log.groups += tail.size();
            if (split > 2) sort(tail.begin(), tail.end(), [](const Token& x, const Token& y) {
                return x.partial.a < y.partial.a;
            });
            walk(0, {});
            if (split <= 2) sweep();
        }
    };

    // No obligations at depth k can be added after its frontier is checked.
    void replay(bool pages) {
        for (int k = 7; k >= 5; k--) {
            Metrics& z = S[k];
            auto unique = minimize(claims[k]);
            for (const G& s : unique) {
                int j;
                if (fast(k, s, j)) continue;
                G g = s;
                sort(g.begin(), g.end(), [](R a, R b) {
                    return area(a) == area(b) ? a > b : area(a) > area(b);
                });
                Interval(k, g, j).run();
            }
            // Optional plain data for the Lean reference checker.
            // Only the minimal mixed states are exported.
            if (pages) {
                for (const G& state : unique) {
                    cout << "page " << k;
                    for (R r : state) cout << ' ' << r;
                    cout << '\n';
                }
            }
            cout << "level " << k << " nodes " << claims[k].size()
                 << " moves " << z.raw << " groups " << z.groups
                 << " peak " << z.peak << " band " << z.range << " tests " << z.checks
                 << " forwarded " << z.leaf << " switched " << z.switched << " minima " << unique.size() << " sec " << ts() << endl;
        }
        cout << "endgame " << solved4.size() << " other " << open4.size() << endl;
    }

    int perform(string file, string hints, bool pages) {
        // Keep a common set of walls plus the additional walls needed
        // when the short shore can split below 46. Check all retained walls.
        if ((B+1)/2 >= 46) goals[8].resize(10);
        readHints(hints);
        seed();
        decode(file);
        for (int k = 4; k <= 7; k++) {
            sheet(k);
            if (k >= 6) boundaries(k);
        }
        boundaries(8);
        root();
        replay(pages);
        cout << "PASS K(" << n << "," << B << ") > 9" << endl;
        return 0;
    }

}

int main(int argc, char** argv) {
    try {
        bool pages = argc == 6 && string(argv[5]) == "--pages";
        if (argc != 5 && !pages)
            throw runtime_error("usage: sweep coeff.txt A B route.txt [--pages]");
        for (int i : {2, 3})
            if (string(argv[i]).find_first_not_of("0123456789") != string::npos)
                throw runtime_error("invalid size");
        cert::n = stoi(argv[2]);
        cert::B = stoi(argv[3]);
        cert::need(cert::B > 0 && cert::B <= 92 && cert::B <= cert::n && cert::n <= 113,
                   "root outside supported range");
        return cert::perform(argv[1], argv[4], pages);
    } catch (const exception& e) {
        cerr << "FAILED: " << e.what() << endl;
        return 1;
    }

}
