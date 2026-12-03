# Sylvie Terminal - Bash profile for login shells
# This file is sourced by login shells (bash -l)

# Source .bashrc if it exists
if [ -f ~/.bashrc ]; then
    . ~/.bashrc
fi

# Source system bashrc if it exists
if [ -f /app/.bashrc ]; then
    . /app/.bashrc
fi