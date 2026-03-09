#!/bin/bash
cd /home

for user in *; do
    if [ -d "$user" ]; then
        cp -r /home/almohawis/script/etc/ "/home/$user/"
        chown -R "$user:$user" "/home/$user/"
    fi
done
