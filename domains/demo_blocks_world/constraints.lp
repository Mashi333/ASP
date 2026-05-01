% Goal at final state time horizon+1
:- not on(b,a,horizon+1).
:- not on(c,b,horizon+1).

% Prefer fewer moves (solver will choose minimum)
:~ occurs(move(B,To),T). [1@1,B,To,T]



