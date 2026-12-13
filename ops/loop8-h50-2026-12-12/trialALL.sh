#!/usr/bin/env bash
cd ~/handover/h50
NOP60=1 NOOWN=1 bash trialV.sh K 8
VAR=V1 NOOWN=1 bash trialV.sh X1 8
VAR=V2 NOOWN=1 bash trialV.sh X2 8
echo ALLFINISHED
