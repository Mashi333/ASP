occurs(move(a,table),1).
moved(B,T) :- occurs(move(B,_),T).
#show moved/2.
