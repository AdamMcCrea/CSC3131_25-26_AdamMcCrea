#!/bin/sh
for key in $(cat /vault/config/unseal.txt); do
    vault operator unseal $key
done