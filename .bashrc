#
# ~/.bashrc
#

[[ $- != *i* ]] && return

alias ls='ls --color=auto'
alias grep='grep --color=auto'
PS1='[\u@\h \W]\$ '

fastfetch --logo none --logo-padding-left 0 --pipe false > ~/.cache/fetch.txt

if [[ -n $PS1 ]]; then
	python3 ~/.config/fastfetch/lake.py 0.04
fi
