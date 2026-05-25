
int main()
{
    int x = 0;
    int y, z;

//Line A
assert((x == 0 || z >= y));
    while(x < 5) {
assert((x == 0 || z >= y));
//Line A
       x += 1;
       if( z <= y) {
          y = z;
       }
assert((x == 0 || z >= y));
}
}