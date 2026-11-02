#!/usr/bin/env nextflow

nextflow.enable.dsl=2

params.base_dir = workflow.launchDir

process run_script1 {

    output:
    path "script1.done"

    script:
    """
    (
     	cd "${params.base_dir}"

        python script1.py
    )

    touch script1.done
    """
}


process run_script2 {

    input:
    path previous_done

    output:
    path "script2.done"


    script:
    """
    (
        cd "${params.base_dir}"

        python script2.py         
    )

    touch script2.done
    """
}

process run_script3 {
    
    input:
    path previous_done

    output:
    path "script3.done"

    script:
    """
    (
        cd "${params.base_dir}"

        python script3.py         
    )

    touch script3.done
    """
}


workflow {
    script1_done = run_script1()
    script2_done = run_script2(script1_done)
    script3_done = run_script3(script2_done)
}
