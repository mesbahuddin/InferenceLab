# Model as min-cost assignment to discover structure.
# Forward: T ops, weights w=T..1. Actions: X flip (mult T-w), Y flip (mult w),
# s1 toggle off@high g1 on@low g2 (mult T-g1+g2).
# Try: decide toggle set S (subset of s1). Then T = p+q+2|S|.
# Hypothesis ordering: s1-offs at top weights, X next, then Y and s1-ons at bottom
# assigned so that "effective marginal C" decreasing with weight.
# Instead of guessing, brute force the assignment for small N via DP over weights.
