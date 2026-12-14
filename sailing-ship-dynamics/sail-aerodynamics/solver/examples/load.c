#include "slmar.h"
#include <math.h>
#include <stdio.h>
int main(void) {
    const double in[SLMAR_INPUTS] = {1,1,-12,-12,-7,-4,0,0,0};
    double out[SLMAR_OUTPUTS] = {0};
    int status = slmar_v1(in,SLMAR_INPUTS,out,SLMAR_OUTPUTS);
    if (status != 0) return 1;
    double drive = out[0] + out[SLMAR_SAIL_STRIDE];
    printf("Forward force %.3f N\n", drive);
    return !(fabs(drive - 436.3584) < 0.001);
}
