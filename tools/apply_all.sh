# Shell script to apply all kubernetes files to cluster
#!/bin/bash
set -e

# Applying namespaces
echo "Applying Namespaces"
kubectl apply -f ./tools/namespace.yaml

# Applying KEDA
echo "Applying KEDA for scaling"
kubectl apply --server-side --force-conflicts -f https://github.com/kedacore/keda/releases/download/v2.11.0/keda-2.11.0.yaml

# Adding secrets.env to cluster
echo "Adding secrets file"
kubectl delete secret secrets -n observability --ignore-not-found
kubectl create secret generic secrets -n observability --from-env-file=secrets.env


echo "Applying all YAML files for Kubernetes"

# applying all kubernetes yaml files in tools directory
for dir in tools/*/; do
  for knet in "$dir"*.yaml; do
    [ -e "$knet" ] || continue # skipping if no file
    # skipping non-kubernetes files (tempo.yaml)
    if [[ "$knet" == *"tempo.yaml" ]]; then
      echo "Skipping $knet (Not for Kubernetes)"
      continue
    fi

    echo "Applying $knet"
    kubectl apply -f "$knet" # applying kubernetes file
    echo "Application Successful"
  done
done

echo "All kubernetes files applied"
echo "App now available at: http://localhost:30080/"

