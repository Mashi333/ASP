% Blocks World domain (table can hold multiple blocks)
#const horizon=6.
time(1..horizon).
stime(1..horizon+1).

block(a;b;c).
place(table).
place(X) :- block(X).

% ----------------------------
% clear is ONLY for blocks
% ----------------------------
clear(B,T) :- block(B), not on(_,B,T), stime(T).

% ----------------------------
% Actions: at most one move per time step
% ----------------------------
0 { occurs(move(B,To),T) : block(B), place(To) } 1 :- time(T).

% no self support
:- occurs(move(B,B),T), time(T).

% Preconditions
:- occurs(move(B,_),T), not clear(B,T), time(T).
% if destination is a block, it must be clear
:- occurs(move(_,To),T), block(To), not clear(To,T), time(T).
% destination = table is always allowed (no clear(table,T) needed)

% ----------------------------
% Dynamics (effects + inertia)
% ----------------------------
moved(B,T) :- occurs(move(B,_),T), time(T).

on(B,To,T+1) :- occurs(move(B,To),T), time(T).
on(B,P,T+1)  :- on(B,P,T), not moved(B,T), time(T).

% ----------------------------
% Well-formedness
% Each block on exactly one place each state time
% ----------------------------
:- on(B,P1,T), on(B,P2,T), P1!=P2, block(B), place(P1), place(P2), stime(T).
:- block(B), stime(T), not 1 { on(B,P,T) : place(P) }.

% Only one block can sit on a block at a time (table can hold many)
:- on(X,B,T), on(Y,B,T), X!=Y, block(B), stime(T).

% Avoid 2-cycles
:- on(B1,B2,T), on(B2,B1,T), block(B1), block(B2), stime(T).

#show occurs/2.

