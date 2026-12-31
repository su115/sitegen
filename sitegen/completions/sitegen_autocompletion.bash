
_sitegen_completion() {
    local cur prev command
    COMPREPLY=()

    cur="${COMP_WORDS[COMP_CWORD]}"
    prev="${COMP_WORDS[COMP_CWORD-1]}"
    command="${COMP_WORDS[1]}"

    local commands="init build regenerate size seo-scan site-names completion"

    if [[ ${COMP_CWORD} -eq 1 ]]; then
        COMPREPLY=( $(compgen -W "$commands" -- "$cur") )
        return
    fi

    case "$command" in
        build)
            case "$prev" in
                --site)
                    local sites
                    sites="$(sitegen site-names 2>/dev/null)"
                    COMPREPLY=( $(compgen -W "$sites" -- "$cur") )
                    return
                    ;;
                --data)
                    COMPREPLY=( $(compgen -f -- "$cur") )
                    return
                    ;;
                --version)
                    return
                    ;;
            esac

            COMPREPLY=( $(compgen -W "--site --data --version -h --help" -- "$cur") )
            ;;

        seo-scan)
            COMPREPLY=( $(compgen -W "--verbose -h --help" -- "$cur") )
            ;;

        completion)
            COMPREPLY=( $(compgen -W "bash -h --help" -- "$cur") )
            ;;

        init|regenerate|size|site-names)
            COMPREPLY=( $(compgen -W "-h --help" -- "$cur") )
            ;;
    esac
}

complete -F _sitegen_completion sitegen

