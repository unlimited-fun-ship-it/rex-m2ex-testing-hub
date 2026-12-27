// rex_testhub - detect an installed REX/M2EX build, list applicable test packs,
// and install modfolder/overlay packs. C++17, no third-party dependencies.
//
// Build:
//   g++ -std=c++17 -O2 -o rex_testhub tools/rex_testhub.cpp
//   x86_64-w64-mingw32-g++ -std=c++17 -O2 -static -o rex_testhub.exe tools/rex_testhub.cpp

#include <algorithm>
#include <cctype>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <optional>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace fs = std::filesystem;
using std::string;
using std::vector;

// ------------------------------- tiny JSON ---------------------------------
struct J {
    enum T { NUL, BOOL, NUM, STR, ARR, OBJ } t = NUL;
    bool b = false;
    double n = 0;
    string s;
    vector<J> a;
    std::map<string, J> o;
    const J& operator[](const string& k) const { static J nullj; auto it = o.find(k); return it == o.end() ? nullj : it->second; }
    string str(const string& d = "") const { return t == STR ? s : d; }
    bool boolean(bool d = false) const { return t == BOOL ? b : d; }
    const vector<J>& arr() const { static vector<J> empty; return t == ARR ? a : empty; }
    bool is_null() const { return t == NUL; }
};
class JP {
    const string& in; size_t p = 0;
    [[noreturn]] void bad(const char* m) { throw std::runtime_error(string("matrix JSON: ") + m + " at byte " + std::to_string(p)); }
    void ws() { while (p < in.size() && (in[p]==' '||in[p]=='\t'||in[p]=='\r'||in[p]=='\n')) ++p; }
    char get() { if (p >= in.size()) bad("unexpected EOF"); return in[p++]; }
    void expect(char c) { ws(); if (get() != c) bad("unexpected character"); }
    static void utf8(string& out, unsigned cp) {
        if (cp < 0x80) out += char(cp);
        else if (cp < 0x800) { out += char(0xC0|(cp>>6)); out += char(0x80|(cp&0x3F)); }
        else if (cp < 0x10000) { out += char(0xE0|(cp>>12)); out += char(0x80|((cp>>6)&0x3F)); out += char(0x80|(cp&0x3F)); }
        else { out += char(0xF0|(cp>>18)); out += char(0x80|((cp>>12)&0x3F)); out += char(0x80|((cp>>6)&0x3F)); out += char(0x80|(cp&0x3F)); }
    }
    string parse_string() {
        expect('"'); string out;
        while (true) {
            char c = get();
            if (c == '"') break;
            if (static_cast<unsigned char>(c) < 0x20) bad("control character in string");
            if (c != '\\') { out += c; continue; }
            char e = get();
            switch (e) {
                case '"': out += '"'; break; case '\\': out += '\\'; break; case '/': out += '/'; break;
                case 'b': out += '\b'; break; case 'f': out += '\f'; break; case 'n': out += '\n'; break;
                case 'r': out += '\r'; break; case 't': out += '\t'; break;
                case 'u': {
                    unsigned cp = 0;
                    for (int i = 0; i < 4; ++i) { char h = get(); cp <<= 4; if (h>='0'&&h<='9') cp |= h-'0'; else if (h>='a'&&h<='f') cp |= h-'a'+10; else if (h>='A'&&h<='F') cp |= h-'A'+10; else bad("bad unicode escape"); }
                    utf8(out, cp); break;
                }
                default: bad("bad escape");
            }
        }
        return out;
    }
    J parse_value() {
        ws(); if (p >= in.size()) bad("unexpected EOF");
        char c = in[p];
        if (c == '{') { ++p; J j; j.t = J::OBJ; ws(); if (p < in.size() && in[p] == '}') { ++p; return j; }
            while (true) { string k = parse_string(); expect(':'); j.o[k] = parse_value(); ws(); char d = get(); if (d == '}') break; if (d != ',') bad("expected , or }"); }
            return j; }
        if (c == '[') { ++p; J j; j.t = J::ARR; ws(); if (p < in.size() && in[p] == ']') { ++p; return j; }
            while (true) { j.a.push_back(parse_value()); ws(); char d = get(); if (d == ']') break; if (d != ',') bad("expected , or ]"); }
            return j; }
        if (c == '"') { J j; j.t = J::STR; j.s = parse_string(); return j; }
        if (c == 't') { if (in.compare(p,4,"true")) bad("bad literal"); p += 4; J j; j.t = J::BOOL; j.b = true; return j; }
        if (c == 'f') { if (in.compare(p,5,"false")) bad("bad literal"); p += 5; J j; j.t = J::BOOL; j.b = false; return j; }
        if (c == 'n') { if (in.compare(p,4,"null")) bad("bad literal"); p += 4; return J{}; }
        size_t start = p;
        if (in[p] == '-') ++p;
        while (p < in.size() && (std::isdigit(static_cast<unsigned char>(in[p])) || in[p]=='.'||in[p]=='e'||in[p]=='E'||in[p]=='+'||in[p]=='-')) ++p;
        if (p == start) bad("bad number");
        J j; j.t = J::NUM; j.n = std::stod(in.substr(start, p-start)); return j;
    }
public:
    explicit JP(const string& text) : in(text) {}
    J parse() { J v = parse_value(); ws(); if (p != in.size()) bad("trailing data"); return v; }
};

struct Build { string commit, label, date; vector<string> engines, features; };
struct Pack { string id, engine, path, status, install; vector<string> requirements; bool has_path = false; };

struct Matrix { vector<Build> builds; vector<Pack> packs; fs::path source; };

static string read_file(const fs::path& p) {
    std::ifstream f(p, std::ios::binary);
    if (!f) throw std::runtime_error("cannot open " + p.string());
    std::ostringstream ss; ss << f.rdbuf(); return ss.str();
}
static vector<string> str_array(const J& j) { vector<string> r; for (const auto& e : j.arr()) r.push_back(e.str()); return r; }
static Matrix load_matrix(const fs::path& p) {
    J root = JP(read_file(p)).parse();
    Matrix m; m.source = fs::absolute(p).parent_path();
    for (const auto& b : root["builds"].arr()) {
        Build x; x.commit = b["commit"].str(); x.label = b["label"].str(); x.date = b["date"].str();
        x.engines = str_array(b["engines"]); x.features = str_array(b["features"]); m.builds.push_back(x);
    }
    for (const auto& pj : root["packs"].arr()) {
        Pack x; x.id = pj["id"].str(); x.engine = pj["engine"].str(); x.path = pj["path"].str();
        x.status = pj["status"].str(); x.install = pj["install"].str();
        x.requirements = str_array(pj["requires_build_features"]); x.has_path = !pj["path"].is_null() && !x.path.empty();
        m.packs.push_back(x);
    }
    return m;
}
static fs::path find_matrix(const fs::path& cli, const fs::path& exe_dir) {
    if (!cli.empty()) return cli;
    vector<fs::path> c = { exe_dir/"matrix.json", fs::current_path()/"matrix.json", fs::current_path()/"../matrix.json", fs::current_path()/"tools"/"../matrix.json" };
    for (const auto& p : c) if (fs::is_regular_file(p)) return p;
    return "matrix.json";
}

// ------------------------------ build detection ----------------------------
static vector<std::pair<string, fs::path>> find_engines(const fs::path& game) {
    vector<std::pair<string, fs::path>> out;
    auto add = [&](const char* n, const char* e) { fs::path p = game / n; if (fs::is_regular_file(p)) out.push_back({e, p}); };
    add("REX.exe", "rex");
    if (fs::is_regular_file(game/"M2EX.exe")) add("M2EX.exe", "m2ex");
    else add("medieval2.exe", "m2ex");
    return out;
}
static std::optional<string> scan_binary(const fs::path& exe, string& date_out) {
    std::ifstream f(exe, std::ios::binary);
    if (!f) return std::nullopt;
    const string marker = "development x";
    string tail; vector<char> buf(4 * 1024 * 1024);
    while (f) {
        f.read(buf.data(), static_cast<std::streamsize>(buf.size()));
        string data = tail + string(buf.data(), static_cast<size_t>(f.gcount()));
        size_t pos = data.find(marker);
        if (pos != string::npos) {
            size_t q = pos + marker.size();
            if (q + 2 <= data.size() && (data.compare(q, 2, "64") == 0 || data.compare(q, 2, "86") == 0)) {
                q += 2; while (q < data.size() && (data[q] == ' ' || data[q] == '\t')) ++q;
                size_t start = q; while (q < data.size() && std::isxdigit(static_cast<unsigned char>(data[q]))) ++q;
                if (q - start >= 7 && q - start <= 40) {
                    string h = data.substr(start, q - start);
                    std::transform(h.begin(), h.end(), h.begin(), [](unsigned char c){ return char(std::tolower(c)); });
                    size_t d = data.find("Dec 2026");
                    (void)d;
                    date_out.clear(); return h;
                }
            }
        }
        tail = data.size() > 256 ? data.substr(data.size() - 256) : data;
    }
    return std::nullopt;
}
static std::optional<string> scan_log(const fs::path& game, string& date_out) {
    fs::path log = game / "system.log.txt";
    if (!fs::is_regular_file(log)) return std::nullopt;
    string text = read_file(log);
    size_t p = text.find("Build: development x");
    if (p == string::npos) return std::nullopt;
    p = text.find("x", p + 8); if (p == string::npos) return std::nullopt;
    p += 1; while (p < text.size() && (text[p] == '6' || text[p] == '4' || text[p] == '8')) ++p;
    while (p < text.size() && !std::isxdigit(static_cast<unsigned char>(text[p]))) ++p;
    size_t s = p; while (p < text.size() && std::isxdigit(static_cast<unsigned char>(text[p]))) ++p;
    if (p - s < 7) return std::nullopt;
    string h = text.substr(s, std::min<size_t>(p - s, 40));
    std::transform(h.begin(), h.end(), h.begin(), [](unsigned char c){ return char(std::tolower(c)); });
    return h;
}
static const Build* match_build(const Matrix& m, const string& engine, const string& commit) {
    for (const auto& b : m.builds) {
        if (std::find(b.engines.begin(), b.engines.end(), engine) == b.engines.end()) continue;
        if (!commit.empty() && (b.commit.rfind(commit, 0) == 0 || commit.rfind(b.commit, 0) == 0)) return &b;
    }
    return nullptr;
}
static bool has_all(const Build* b, const vector<string>& req) {
    if (!b) return false;
    for (const auto& f : req) if (std::find(b->features.begin(), b->features.end(), f) == b->features.end()) return false;
    return true;
}

// -------------------------------- install ----------------------------------
static void copy_tree(const fs::path& src, const fs::path& dst) {
    if (!fs::exists(src)) throw std::runtime_error("source missing: " + src.string());
    for (auto it = fs::recursive_directory_iterator(src); it != fs::recursive_directory_iterator(); ++it) {
        fs::path rel = fs::relative(it->path(), src);
        fs::path out = dst / rel;
        if (it->is_directory()) fs::create_directories(out);
        else { fs::create_directories(out.parent_path()); fs::copy_file(it->path(), out, fs::copy_options::overwrite_existing); std::cout << "copy " << out << "\n"; }
    }
}

static fs::path launch_bat_path(const fs::path& game, const string& id) {
    return game / (id + ".bat");
}

static void write_launch_bat(const fs::path& game, const string& id, const string& engine) {
    fs::path bat = launch_bat_path(game, id);
    std::ofstream f(bat, std::ios::binary | std::ios::trunc);
    if (!f) throw std::runtime_error("cannot write " + bat.string());
    f << "@echo off\r\n";
    f << "cd /d \"%~dp0\"\r\n";
    if (engine == "m2ex") {
        f << "if exist M2EX.exe (\r\n";
        f << "  M2EX.exe -mod:mods/" << id << "\r\n";
        f << ") else (\r\n";
        f << "  medieval2.exe -mod:mods/" << id << "\r\n";
        f << ")\r\n";
    } else {
        f << "if exist REX.exe (\r\n";
        f << "  REX.exe -mod:mods/" << id << " -nm\r\n";
        f << ") else (\r\n";
        f << "  echo REX.exe not found in this folder.\r\n";
        f << ")\r\n";
    }
    f << "if errorlevel 1 pause\r\n";
    std::cout << "launcher " << bat << "\n";
}

// More works: offline sibling list (no network, no matrix needed). Edit to update.
struct MoreWork { const char* name; const char* url; const char* description; };
static const MoreWork MORE_WORKS[] = {
    {"m2tw-build-tool", "https://github.com/unlimited-fun-ship-it/m2tw-build-tool",
     "Build pipeline, launcher and PyQt5 Build Manager for REX/M2EX."},
    {"rex-m2ex-menu-campaign-battle-ui-editor",
     "https://github.com/unlimited-fun-ship-it/rex-m2ex-menu-campaign-battle-ui-editor",
     "Menu, campaign and battle UI editor for REX/M2EX."},
    {"rex-m2ex-save-editor", "https://github.com/unlimited-fun-ship-it/rex-m2ex-save-editor",
     "Standalone campaign save editor for REX and M2EX."},
    {"totalwar-script-converter", "https://github.com/unlimited-fun-ship-it/totalwar-script-converter",
     "Converts classic Total War / REX campaign scripts to Squirrel."},
    {"rex-squirrel-guide", "https://github.com/unlimited-fun-ship-it/rex-squirrel-guide",
     "Squirrel/Quirrel scripting guide for the REX community patch."},
    {"squirrel-api-documentation", "https://github.com/unlimited-fun-ship-it/squirrel-api-documentation",
     "Squirrel/Quirrel API documentation parser."},
};
static const char* const ALL_PROJECTS_URL = "https://github.com/unlimited-fun-ship-it?tab=repositories";

static string format_more_works() {
    string out = "More works (REX/M2EX projects by unlimited-fun-ship-it):\n";
    for (const MoreWork& work : MORE_WORKS) {
        out += "  "; out += work.name; out += " - "; out += work.description; out += "\n    ";
        out += work.url; out += "\n";
    }
    out += "All my public projects: "; out += ALL_PROJECTS_URL;
    return out;
}

static void usage() {
    std::cout <<
      "rex_testhub - REX/M2EX build detector and private test-pack installer\n\n"
      "  rex_testhub check --game-dir <path> [--matrix <matrix.json>] [--json]\n"
      "  rex_testhub list [--matrix <matrix.json>]\n"
      "  rex_testhub install --pack <id> --game-dir <path> [--matrix <matrix.json>] [--force]\n"
      "  rex_testhub batch --game-dir <path> [--matrix <matrix.json>] [--force]\n"
      "  rex_testhub --more-works\n"
      "  rex_testhub help\n\n"
      "Packs with install=modfolder are copied to <game>/mods/<pack-id>;\n"
      "a <pack-id>.bat launcher is written to the game directory.\n";
}

int main(int argc, char** argv) {
    try {
        if (argc < 2) { usage(); return 2; }
        string cmd = argv[1];
        if (cmd == "help" || cmd == "--help" || cmd == "-h") { usage(); return 0; }
        if (cmd == "--more-works" || cmd == "more-works") {
            std::cout << format_more_works() << "\n";
            return 0;
        }
        std::map<string,string> args;
        bool json = false, force = false;
        for (int i = 2; i < argc; ++i) {
            string a = argv[i];
            if (a == "--json") { json = true; continue; }
            if (a == "--force") { force = true; continue; }
            if (a == "--offline") continue;
            if (i + 1 < argc) args[a] = argv[++i];
        }
        fs::path matrix_path = find_matrix(args["--matrix"], fs::absolute(argv[0]).parent_path());
        Matrix m = load_matrix(matrix_path);
        if (cmd == "list") {
            for (const auto& p : m.packs) std::cout << p.id << "\t" << p.engine << "\t" << p.status << "\t" << (p.has_path ? p.path : "(no public path)") << "\n";
            return 0;
        }
        if (cmd == "check") {
            if (args["--game-dir"].empty()) { std::cerr << "check needs --game-dir\n"; return 2; }
            fs::path game = args["--game-dir"];
            auto engines = find_engines(game);
            if (engines.empty()) { std::cerr << "no REX.exe/M2EX.exe found in " << game << "\n"; return 1; }
            for (const auto& [engine, exe] : engines) {
                string date; auto commit = scan_binary(exe, date);
                if (!commit) commit = scan_log(game, date);
                const Build* b = commit ? match_build(m, engine, *commit) : nullptr;
                if (json) std::cout << "{\"engine\":\"" << engine << "\",\"exe\":\"" << exe.string() << "\",\"build\":\"" << (commit ? *commit : "") << "\",\"matched\":" << (b ? "true" : "false") << "}\n";
                else {
                    std::cout << "Engine: " << engine << "  exe: " << exe << "\n";
                    std::cout << "Build:  " << (commit ? *commit : "unknown") << "\n";
                    if (b) std::cout << "Matrix: " << b->label << " (" << b->date << ")\n"; else std::cout << "Matrix: build not listed\n";
                    for (const auto& p : m.packs) {
                        if (p.engine != engine) continue;
                        bool supported = has_all(b, p.requirements);
                        std::cout << "  [" << (b ? (supported ? "APPLIES" : "NOT-SUPPORTED") : "UNKNOWN-BUILD") << "] "
                                  << p.id << " status=" << p.status << "\n";
                    }
                }
            }
            return 0;
        }
        if (cmd == "batch") {
            if (args["--game-dir"].empty()) { std::cerr << "batch needs --game-dir\n"; return 2; }
            fs::path game = args["--game-dir"];
            int made = 0;
            for (const auto& p : m.packs) {
                if (!p.has_path || p.install != "modfolder") continue;
                fs::path moddir = game / "mods" / p.id;
                if (!fs::is_directory(moddir)) continue;
                fs::path bat = launch_bat_path(game, p.id);
                if (fs::exists(bat) && !force) { std::cout << "exists " << bat << "\n"; continue; }
                write_launch_bat(game, p.id, p.engine);
                ++made;
            }
            std::cout << "launchers written: " << made << "\n";
            return 0;
        }
        if (cmd == "install") {
            string id = args["--pack"];
            fs::path game = args["--game-dir"];
            if (id.empty() || game.empty()) { std::cerr << "install needs --pack and --game-dir\n"; return 2; }
            auto it = std::find_if(m.packs.begin(), m.packs.end(), [&](const Pack& p){ return p.id == id; });
            if (it == m.packs.end() || !it->has_path) { std::cerr << "unknown pack/path: " << id << "\n"; return 1; }
            fs::path packdir = m.source / it->path;
            fs::path destination = game / "mods" / id;
            if (it->install == "modfolder") {
                if (fs::exists(destination) && !force) { std::cerr << "already exists: " << destination << " (use --force)\n"; return 1; }
                fs::create_directories(destination);
                copy_tree(packdir / "modfolder", destination);
            } else {
                std::cerr << "this C++ build only installs modfolder packs; use the Python installer for overlay packs\n"; return 1;
            }
            write_launch_bat(game, id, it->engine);
            std::cout << "Installed " << id << " to " << destination << "\n";
            return 0;
        }
        usage(); return 2;
    } catch (const std::exception& e) { std::cerr << "error: " << e.what() << "\n"; return 1; }
}
