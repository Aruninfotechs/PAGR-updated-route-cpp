#include <iostream>
#include <fstream>
#include <vector>
#include <sstream>
#include <queue>
#include <map>
using namespace std;

struct Point {
    int z, x, y;
};

struct Net {
    string name;
    vector<Point> pins;
};

int nLayers, xSize, ySize;
vector<vector<vector<int>>> cap;

vector<Net> nets;

/* ----------------- READ CAP ----------------- */
void read_cap(string path) {
    ifstream fin(path);
    fin >> nLayers >> xSize >> ySize;

    cap.resize(nLayers, vector<vector<int>>(ySize, vector<int>(xSize)));

    for(int l=0;l<nLayers;l++){
        for(int y=0;y<ySize;y++){
            for(int x=0;x<xSize;x++){
                fin >> cap[l][y][x];
            }
        }
    }
    fin.close();
}

/* ----------------- READ NET ----------------- */
void read_net(string path) {
    ifstream fin(path);
    int n;
    fin >> n;
    for(int i=0;i<n;i++){
        Net net;
        fin >> net.name;
        int pins;
        fin >> pins;
        for(int p=0;p<pins;p++){
            Point pt;
            fin >> pt.z >> pt.x >> pt.y;
            net.pins.push_back(pt);
        }
        nets.push_back(net);
    }
    fin.close();
}

/* ----------------- ROUTE ONE NET ----------------- */
vector<Point> route_net(Net &net) {
    // simple Manhattan routing between first two pins
    vector<Point> path;
    Point a = net.pins[0];
    Point b = net.pins[1];

    int x=a.x, y=a.y, z=a.z;

    while(x != b.x) {
        x += (b.x > x ? 1 : -1);
        path.push_back({z,x,y});
    }
    while(y != b.y) {
        y += (b.y > y ? 1 : -1);
        path.push_back({z,x,y});
    }
    return path;
}

/* ----------------- MAIN ----------------- */
int main(int argc, char* argv[]) {
    if(argc != 4){
        cout << "Usage: router capfile netfile output\n";
        return 0;
    }

    read_cap(argv[1]);
    read_net(argv[2]);

    ofstream out(argv[3]);

    for(auto &net : nets){
        auto path = route_net(net);
        out << net.name << "\n(\n";
        for(int i=0;i<path.size()-1;i++){
            out << path[i].x << " " << path[i].y << " " << path[i].z << " ";
            out << path[i+1].x << " " << path[i+1].y << " " << path[i+1].z << "\n";
        }
        out << ")\n";
    }
    out.close();

    cout << "Routing finished\n";
    return 0;
}
