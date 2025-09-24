#include<iostream>
#include<fstream>
using namespace std;

int main(){

    ifstream test("in.txt");
    if(!test.is_open()){
        cout << "????" << endl;
        cout << "你好" << endl;
        return 1;
    }
    test.close();
    
    freopen("in.txt","rt",stdin);
    freopen("out.txt","wt",stdout);
    
    int n;
    cin >> n;
    int a[n];
    for(int i = 0; i < n; i++)
        a[i] = i;
    for(int i = 0; i < n; i++)
        cout << a[i];
    return 0;
}