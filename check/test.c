int main() {
  // variable declarations
  int x;
  int y;
  // pre-conditions
  (x = 1);
  (y = 0);
  // loop body
//Line A
assert((x >= y));
  while ((y < 100000)) {
assert((x >= y));
//Line A
    {
    (x  = (x + y));
    (y  = (y + 1));
    }

assert((x >= y));
}
}