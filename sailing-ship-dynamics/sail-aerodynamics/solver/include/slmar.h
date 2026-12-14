#ifndef SLMAR_SAIL_H
#define SLMAR_SAIL_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
enum { SLMAR_INPUTS=9, SLMAR_OUTPUTS=116, SLMAR_SAIL_STRIDE=56,
       SLMAR_ROWS=8, SLMAR_COLS=6, SLMAR_PRESSURES=8,
       SLMAR_AXIS=112, SLMAR_PITCH=115 };
/* See ABI.md for units, signs and error codes. Use separate, aligned arrays.
   The output array must be initialized, for example double out[116] = {0}. */
/* Optional rig array, six positive numbers in the order specified in ABI.md. */
int32_t slmar_rig_v2(const double *rig, size_t count, const double *input, size_t n,
                     double *output, size_t m);
int32_t slmar_v1(const double *input, size_t n, double *output, size_t m);
#ifdef __cplusplus
}
#endif
#endif
