// rex_feature_scan - report which catalogued features a mod uses.
// C++17, no third-party dependencies.
#include <algorithm>
#include <cctype>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <vector>
namespace fs = std::filesystem;
using std::string; using std::vector;

struct Feature { string id, category, kind, list, contains, desc; vector<string> values; vector<string> contains_values; vector<string> hits; };
static string lower(string s) { std::transform(s.begin(), s.end(), s.begin(), [](unsigned char c){ return char(std::tolower(c)); }); return s; }
static vector<string> split(const string& s, char sep) { vector<string> out; std::stringstream ss(s); string p; while (std::getline(ss,p,sep)) { if (!p.empty()) out.push_back(p); } return out; }
static vector<Feature> load_catalog(const fs::path& p) {
    std::ifstream f(p); if (!f) throw std::runtime_error("cannot open catalog " + p.string());
    vector<Feature> out; string line;
    while (std::getline(f,line)) {
        if (line.empty() || line[0]=='#') continue;
        auto c=split(line,'\t'); if (c.size()<5) continue;
        Feature x; x.id=c[0]; x.category=c[1]; x.kind=c[2]; x.list=c[3]; x.contains=c.size()>4?c[4]:""; x.desc=c.size()>5?c[5]:"";
        x.values=split(x.list,','); x.contains_values=split(x.contains,','); out.push_back(x);
    }
    return out;
}
static bool is_text(const fs::path& p) {
    static const std::set<string> ext={".txt",".xml",".lua",".nut",".sq"};
    string e=lower(p.extension().string()); return ext.count(e)>0;
}
static bool token_in(const string& line, const string& tok) {
    const string l=lower(line), t=lower(tok); size_t pos=0;
    auto word=[](unsigned char c){ return std::isalnum(c)||c=='_'; };
    while ((pos=l.find(t,pos))!=string::npos) {
        bool left=pos==0 || !word((unsigned char)l[pos-1]);
        size_t e=pos+t.size(); bool right=e>=l.size() || !word((unsigned char)l[e]);
        if (left&&right) return true;
        pos=e;
    }
    return false;
}
static void scan(const fs::path& root, vector<Feature>& features) {
    vector<fs::path> files;
    for (auto it=fs::recursive_directory_iterator(root); it!=fs::recursive_directory_iterator(); ++it) {
        if (!it->is_regular_file() || !is_text(it->path())) continue;
        if (it->path().filename()=="features.tsv") continue;
        files.push_back(it->path());
    }
    std::map<string, vector<string>> file_texts;
    for (const auto& p: files) {
        std::ifstream f(p); if (!f) continue; std::stringstream ss; ss<<f.rdbuf(); file_texts[p.string()]=split(ss.str(),'\n');
    }
    for (auto& f: features) {
        if (f.kind=="token") {
            for (const auto& [path, lines]: file_texts) {
                for (size_t i=0;i<lines.size();++i) {
                    for (const auto& t: f.values) if (token_in(lines[i],t)) {
                        std::ostringstream h; h<<fs::relative(path,root).string()<<":"<<(i+1); f.hits.push_back(h.str());
                    }
                }
            }
        } else if (f.kind=="file") {
            for (const auto& p: files) {
                if (p.filename().string()!=f.values[0]) continue;
                bool ok=f.contains_values.empty();
                if (!ok) {
                    std::ifstream in(p); std::stringstream ss; ss<<in.rdbuf(); string text=lower(ss.str());
                    for (const auto& c: f.contains_values) if (text.find(lower(c))!=string::npos) { ok=true; break; }
                }
                if (ok) f.hits.push_back(fs::relative(p,root).string());
            }
        }
    }
}
int main(int argc, char** argv) {
    try {
        if (argc<3) { std::cerr<<"usage: rex_feature_scan --mod-dir <mod> [--catalog features.tsv] [--json]\n"; return 2; }
        fs::path mod, catalog=fs::path(argv[0]).parent_path()/"features.tsv"; bool json=false;
        for (int i=1;i<argc;++i) { string a=argv[i];
            if (a=="--mod-dir"&&i+1<argc) mod=argv[++i];
            else if (a=="--catalog"&&i+1<argc) catalog=argv[++i];
            else if (a=="--json") json=true;
        }
        if (mod.empty()) { std::cerr<<"--mod-dir required\n"; return 2; }
        auto features=load_catalog(catalog); scan(mod,features);
        size_t used=0; for (auto& f: features) if (!f.hits.empty()) ++used;
        if (json) {
            std::cout<<"{\"mod\":\""<<mod.string()<<"\",\"used\":"<<used<<",\"total\":"<<features.size()<<",\"features\":[";
            bool first=true; for (auto& f: features) { if (first) first=false; else std::cout<<","; std::cout<<"{\"id\":\""<<f.id<<"\",\"used\":"<<(f.hits.empty()?"false":"true")<<",\"hits\":["; bool fh=true; for (auto& h:f.hits){if(!fh)std::cout<<",";fh=false;std::cout<<"\""<<h<<"\"";} std::cout<<"]}"; }
            std::cout<<"]}\n"; return 0;
        }
        std::cout<<"Mod: "<<mod<<"\nUsed: "<<used<<"/"<<features.size()<<"\n\nUSED\n";
        for (auto& f: features) if (!f.hits.empty()) { std::cout<<"  ["<<f.category<<"] "<<f.id<<" -> "; for (size_t i=0;i<std::min<size_t>(f.hits.size(),3);++i) std::cout<<f.hits[i]<<" "; std::cout<<"\n"; }
        std::cout<<"\nNOT USED\n";
        for (auto& f: features) if (f.hits.empty()) std::cout<<"  ["<<f.category<<"] "<<f.id<<"\n";
        return 0;
    } catch (const std::exception& e) { std::cerr<<"error: "<<e.what()<<"\n"; return 1; }
}
