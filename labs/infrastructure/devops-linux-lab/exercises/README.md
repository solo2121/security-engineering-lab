# Build, ship, block, detect

This is the lab's main exercise. You build a small web page, push it to your own registry, let
Argo CD deploy it, stop a risky change with Kyverno and then catch someone poking around with
Falco. Plan on about half an hour.

You need `control-1` running (with `worker-1` if you have the RAM) and the Harbor password you
chose when you first ran `vagrant up`. Argo CD reads the app's files from GitHub, so the cluster
needs internet access.

Run everything on `control-1`:

```bash
vagrant ssh control-1
```

Set two variables first. If you log out and come back, set them again.

```bash
export KUBECONFIG=/etc/rancher/k3s/k3s.yaml
IP=$(kubectl get node control-1 -o jsonpath='{.status.addresses[?(@.type=="InternalIP")].address}')
echo "$IP"
```

## 1. Build an image and push it to Harbor

```bash
mkdir -p ~/hello-lab && cd ~/hello-lab
echo '<h1>Hello from my lab</h1>' > index.html
cat > Dockerfile <<EOF_DOCKER
FROM $IP:30001/airgap/nginx:alpine
COPY index.html /usr/share/nginx/html/index.html
EOF_DOCKER

docker login "$IP:30001" -u admin
docker build -t "$IP:30001/airgap/hello-lab:v1" .
docker push "$IP:30001/airgap/hello-lab:v1"
```

Open `https://<IP>:30001` in your browser and look in the `airgap` project. Your image is there.
The browser will warn you about the certificate, because Harbor made its own.

## 2. Let Argo CD deploy it

You don't run `kubectl apply` on the app. You tell Argo CD where its files live, and it does the
rest. The files are in [`hello-lab/`](hello-lab/). If you forked the repo, change `repoURL`.

```bash
cat > app.yaml <<EOF_APP
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: hello-lab
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/solo2121/security-engineering-lab.git
    targetRevision: main
    path: labs/infrastructure/devops-linux-lab/exercises/hello-lab
    kustomize:
      images:
        - hello-lab=$IP:30001/airgap/hello-lab:v1
  destination:
    server: https://kubernetes.default.svc
    namespace: hello-lab
  syncPolicy:
    automated:
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
EOF_APP

kubectl apply -f app.yaml
kubectl get application hello-lab -n argocd -w
```

Wait for `Synced` and `Healthy`, then press `Ctrl+C`.

```bash
curl "http://$IP:30080"
```

You should see your heading. Now delete the deployment by hand and watch Argo CD put it back:

```bash
kubectl delete deployment hello-lab -n hello-lab
kubectl get deployment -n hello-lab -w
```

That's the point of GitOps: what's in Git wins.

To see it in the web interface, open `https://<IP>:30004` and log in as `admin`. This prints the
first password:

```bash
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d; echo
```

## 3. Block a risky change with Kyverno

A privileged container can reach almost everything on its node. Add a rule that refuses them in
this namespace:

```bash
cat > no-privileged.yaml <<'EOF_POLICY'
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: no-privileged-in-hello-lab
spec:
  rules:
    - name: no-privileged
      match:
        any:
          - resources:
              kinds:
                - Pod
              namespaces:
                - hello-lab
      validate:
        failureAction: Enforce
        message: "Privileged containers aren't allowed here."
        pattern:
          spec:
            containers:
              - =(securityContext):
                  =(privileged): "false"
EOF_POLICY

kubectl apply -f no-privileged.yaml
kubectl wait --for=condition=Ready clusterpolicy/no-privileged-in-hello-lab --timeout=60s
```

Now try to make your app privileged:

```bash
kubectl patch deployment hello-lab -n hello-lab --type=json \
  -p '[{"op":"add","path":"/spec/template/spec/containers/0/securityContext","value":{"privileged":true}}]'
```

Kubernetes refuses the change and shows your message. The app keeps running as before.

## 4. Catch it with Falco

Kyverno stops bad configuration from getting in. Falco watches what happens once something is
running. Act like an intruder:

```bash
kubectl exec -it -n hello-lab deploy/hello-lab -- sh
```

Inside the container:

```sh
cat /etc/shadow
exit
```

Then ask Falco what it saw:

```bash
kubectl logs -n falco -l app.kubernetes.io/name=falco -c falco --since=5m --prefix \
  | grep hello-lab
```

Look for `Terminal shell in container` and `Read sensitive file untrusted`. Each line says which
pod it was, which user and which command.

## Clean up

Remove the application first, or Argo CD will recreate what you delete.

```bash
kubectl delete application hello-lab -n argocd
kubectl delete namespace hello-lab
kubectl delete clusterpolicy no-privileged-in-hello-lab
```

## Try next

- Push a `v2` with a different heading and change the image in `app.yaml`.
- Write a Kyverno rule that only allows images from your Harbor.
- Add your own [Falco rule](../docs/lab-guide.md#write-a-custom-falco-rule).

## If something goes wrong

| What you see | What to check |
|---|---|
| `docker login` fails | The Harbor password, and `echo "$IP"` |
| Argo CD shows `Unknown` | `kubectl describe application hello-lab -n argocd`; it may not reach GitHub |
| `ImagePullBackOff` | The push in step 1, then `kubectl describe pod -n hello-lab` |
| No Falco lines | Both Falco pods are `Running`: `kubectl get pods -n falco` |
